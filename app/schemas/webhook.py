import json

from fastapi import APIRouter
from fastapi import Depends
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.enums import (
    DilovodDocumentType,
    FiscalStatus,
)
from app.db.database import get_db
from app.db.models.fiscal_document import (
    FiscalDocument,
)
from app.db.models.webhook_event import (
    WebhookEvent,
)
from app.services.fiscalization.service import (
    FiscalizationService,
)
from app.services.fiscalization.status_manager import (
    StatusManager,
)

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

    try:

        payload = json.loads(
            packet
        )

    except Exception as exc:

        raise HTTPException(
            status_code=400,
            detail=f"Invalid packet: {exc}",
        )
    action = payload.get(
        "action"
    )

    if action != "objectChanged":

        return {
            "status": "ignored",
        }