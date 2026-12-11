import json
import logging
import traceback

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.enums import (
    DilovodDocumentType,
    FiscalStatus,
)
from app.core.exceptions import (
    FailurePersistenceError,
)
from app.db.database import get_db
from app.repositories.fiscal_document_repository import (
    FiscalDocumentRepository,
)
from app.repositories.webhook_event_repository import (
    WebhookEventRepository,
)
from app.services.fiscalization.service import (
    FiscalizationService,
)
from app.services.fiscalization.status_manager import (
    StatusManager,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/webhook",
    tags=["webhook"],
)


@router.get("")
async def webhook(
    packet: str,
    session: AsyncSession = Depends(
        get_db
    ),
):
    """
    Dilovod WebHook endpoint.
    """

    #
    # Parse JSON packet.
    #

    try:

        payload = json.loads(packet)

    except Exception as exc:

        raise HTTPException(
            status_code=400,
            detail=f"Invalid packet: {exc}",
        )

    #
    # Validate action.
    #

    if (
        payload.get("action")
        != "objectChanged"
    ):

        return {
            "status": "ignored",
        }

    params = payload.get(
        "params",
        {},
    )

    object_name = params.get(
        "objectName"
    )

    object_id = params.get(
        "id"
    )

    #
    # Process only supported documents.
    #

    if object_name not in {

        DilovodDocumentType.RETAIL_REPORT,

        DilovodDocumentType.SALE_RETURN,

    }:

        return {
            "status": "ignored",
        }

    #
    # Repository layer.
    #

    document_repository = (
        FiscalDocumentRepository(
            session
        )
    )

    webhook_repository = (
        WebhookEventRepository(
            session
        )
    )

    service = (
        FiscalizationService(
            session
        )
    )

    #
    # Transaction #1.
    # Log receipt of webhook.
    #

    await webhook_repository.create(
        action="objectChanged",
        object_name=object_name,
        object_id=object_id,
        payload=payload,
    )

    await session.commit()

    try:

        #
        # Transaction #2.
        # Create or lock lifecycle record.
        #

        fiscal_document = (
            await document_repository
            .get_or_create_locked(
                dilovod_document_id=
                object_id,

                dilovod_document_type=
                object_name,
            )
        )

        #
        # Already completed.
        #

        if StatusManager.is_terminal(
            fiscal_document.status
        ):

            await session.commit()

            return {
                "status": "ignored",
                "reason":
                fiscal_document.status,
            }

        #
        # Offline document is handled
        # separately by worker.
        #

        if (
            fiscal_document.status
            == FiscalStatus.OFFLINE
        ):

            await session.commit()

            return {
                "status": "ignored",
                "reason":
                "offline",
            }

        #
        # Technical errors require
        # explicit administrator retry.
        #

        if (
            StatusManager
            .requires_admin_retry(
                fiscal_document.status,
                fiscal_document.failure_type,
            )
        ):

            await session.commit()

            return {
                "status": "ignored",
                "reason":
                "technical_failure",
            }

        #
        # Transition to PROCESSING.
        #

        if (
            fiscal_document.status
            == FiscalStatus.PENDING
        ):

            await service.mark_processing(
                fiscal_document
            )

        elif (
            StatusManager
            .can_auto_retry(
                fiscal_document.status,
                fiscal_document.failure_type,
            )
        ):

            await service.mark_processing(
                fiscal_document
            )

        else:

            await session.commit()

            return {
                "status": "ignored",
                "reason":
                fiscal_document.status,
            }

        await session.commit()

        #
        # Long phase.
        # No DB lock held here.
        #

        await service.prepare_receipt(
            object_id
        )

        #
        # Final transaction.
        #

        fiscal_document = (
            await document_repository
            .get_locked(
                object_id
            )
        )

        await service.mark_fiscalized(
            fiscal_document
        )

        await webhook_repository.mark_processed(
            object_id
        )

        await session.commit()

        return {
            "status": "accepted",
            "document_id": object_id,
        }

    except Exception as original_exc:

        #
        # Log original exception
        # while context still exists.
        #

        logger.exception(
            "Fiscalization failed"
        )

        original_traceback = "".join(
            traceback.format_exception(
                type(original_exc),
                original_exc,
                original_exc.__traceback__,
            )
        )

        await session.rollback()

        failure_persist_exc = None

        #
        # Attempt to save FAILED state.
        #

        try:

            fiscal_document = (
                await document_repository
                .get_locked(
                    object_id
                )
            )

            if fiscal_document:

                await service.mark_failed(
                    fiscal_document,
                    original_exc,
                )

            await session.commit()

        except Exception as exc:

            failure_persist_exc = exc

            logger.error(
                "Failed to persist FAILED status",
                exc_info=(
                    type(exc),
                    exc,
                    exc.__traceback__,
                ),
            )

            await session.rollback()

        #
        # Attempt to write processing error
        # into webhook event log.
        #

        try:

            await webhook_repository.mark_failed(
                object_id=object_id,
                error=str(original_exc),
            )

            await session.commit()

        except Exception as exc:

            logger.error(
                "Failed to update WebhookEvent",
                exc_info=(
                    type(exc),
                    exc,
                    exc.__traceback__,
                ),
            )

            await session.rollback()

        #
        # Could not save FAILED state.
        #

        if failure_persist_exc:

            raise FailurePersistenceError(
                message=(
                    "Could not persist "
                    "FAILED state"
                ),
                original_exception=
                original_exc,
            ) from failure_persist_exc

        #
        # Propagate original error.
        #

        raise