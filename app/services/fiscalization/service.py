# FiscalizationService
# Файл:
# app/services/fiscalization/service.py
# Это главный оркестратор.
# Он уже знает:
# •	как взять документ из Dilovod
# •	какой ФОП используется
# •	какой экземпляр Cashalot выбрать
# •	куда сохранить результат
# ________________________________________
# Его обязанность:
#
#
# Webhook
#     ↓
# Получить документ Dilovod
#     ↓
# Проверить что не фискализирован
#     ↓
# Найти предпринимателя
#     ↓
# Преобразовать товары
#     ↓
# Преобразовать оплаты
#     ↓
# Создать CashalotReceipt
#     ↓
# (пока заглушка)
#     ↓
# Обновить FiscalDocument

# жизненный цикл документа
# PENDING -> PROCESSING -> FISCALIZED или FAILED или OFFLINE
# app/services/fiscalization/service.py

from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.enums import (
    FailureType,
    FiscalStatus,
)
from app.core.exceptions import (
    CashalotError,
    DilovodError,
    PaymentMappingError,
    TaxMappingError,
)
from app.db.models.fiscal_document import (
    FiscalDocument,
)
from app.schemas.config import (
    EntrepreneurConfig,
)
from app.services.cashalot.config_loader import (
    EntrepreneurNotFoundError,
    get_entrepreneur,
)
from app.services.cashalot.models import (
    CashalotReceipt,
)
from app.services.cashalot.payment_mapper import (
    PaymentMapper,
)
from app.services.cashalot.receipt_builder import (
    ReceiptBuilder,
)
from app.services.dilovod.client import (
    DilovodClient,
)
from app.services.dilovod.mapper import (
    DilovodMapper,
)
from app.services.fiscalization.status_manager import (
    StatusManager,
)


class FiscalizationService:

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:

        self.session = session

        self.dilovod = DilovodClient()

    async def prepare_receipt(
        self,
        document_id: str,
    ) -> tuple[
        CashalotReceipt,
        EntrepreneurConfig,
    ]:

        raw_document = (
            await self.dilovod.get_object(
                document_id
            )
        )

        report = (
            DilovodMapper.to_retail_report(
                raw_document
            )
        )

        entrepreneur = (
            get_entrepreneur(
                report.entrepreneur_id
            )
        )

        items = (
            ReceiptBuilder.build_items(
                report,
                entrepreneur,
            )
        )

        payment = (
            PaymentMapper.build_payment(
                report,
                entrepreneur,
            )
        )

        receipt = CashalotReceipt(
            document_id=(
                report.document_id
            ),
            entrepreneur_id=(
                report.entrepreneur_id
            ),
            total_amount=(
                report.total_amount
            ),
            items=items,
            payment=payment,
        )

        return (
            receipt,
            entrepreneur,
        )

    async def determine_failure_type(
        self,
        exc: Exception,
    ) -> FailureType:

        if isinstance(
            exc,
            (
                TaxMappingError,
                PaymentMappingError,
                EntrepreneurNotFoundError,
                DilovodError,
                CashalotError,
            ),
        ):
            return (
                FailureType.TECHNICAL
            )

        return (
            FailureType.DATA
        )

    async def mark_processing(
        self,
        fiscal_document: FiscalDocument,
    ) -> None:

        fiscal_document.status = StatusManager.change_status(
            fiscal_document.status,
            FiscalStatus.PROCESSING,
        )

        fiscal_document.error_message = None

        fiscal_document.failure_type = None

    async def mark_failed(
        self,
        fiscal_document: FiscalDocument,
        exc: Exception,
    ) -> None:

        fiscal_document.status = StatusManager.change_status(
            fiscal_document.status,
            FiscalStatus.FAILED,
        )

        fiscal_document.error_message = str(exc)

        fiscal_document.failure_type = await self.determine_failure_type(exc)

    async def mark_offline(
        self,
        fiscal_document: FiscalDocument,
    ) -> None:

        fiscal_document.status = StatusManager.change_status(
            fiscal_document.status,
            FiscalStatus.OFFLINE,
        )

    async def mark_fiscalized(
        self,
        fiscal_document: FiscalDocument,
    ) -> None:

        fiscal_document.status = StatusManager.change_status(
            fiscal_document.status,
            FiscalStatus.FISCALIZED,
        )

    async def can_auto_retry(
        self,
        fiscal_document: FiscalDocument,
    ) -> bool:

        return (
            StatusManager.can_auto_retry(
                fiscal_document.status,
                fiscal_document.failure_type,
            )
        )

    async def requires_admin_retry(
        self,
        fiscal_document: FiscalDocument,
    ) -> bool:

        return (
            StatusManager.requires_admin_retry(
                fiscal_document.status,
                fiscal_document.failure_type,
            )
        )

