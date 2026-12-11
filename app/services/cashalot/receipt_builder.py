# ReceiptBuilder
# Файл
# app/services/cashalot/receipt_builder.py
# Преобразует
# Python
# Dilovod retailReport
# в
# Python
# Cashalot ReceiptLst
# Чтобы бизнес-логика не была смешана с COM.
#
# Задача:
# RetailReport
#       ↓
# CashalotReceipt
# Например:
# receipt = ReceiptBuilder.from_retail_report(report)
# Именно этот слой будет превращать данные Dilovod:
#
#
# qty
# price
# discount
# vatTax
# cashAccount
#
# в структуру Cashalot.

# app/services/cashalot/receipt_builder.py

from app.core.exceptions import (
    TaxMappingError,
)
from app.schemas.config import (
    EntrepreneurConfig,
)
from app.schemas.dilovod import (
    RetailReport,
    RetailReportItem,
)
from app.services.cashalot.models import (
    CashalotItem,
)


class ReceiptBuilder:

    @staticmethod
    def _resolve_tax_group(
        vat_tax_id: str,
        entrepreneur: EntrepreneurConfig,
    ) -> str:

        try:
            return entrepreneur.tax_mapping[
                vat_tax_id
            ]

        except KeyError as exc:

            raise TaxMappingError(
                "Tax mapping is not configured "
                f"for vatTax={vat_tax_id}"
            ) from exc

    @staticmethod
    def _build_item(
        item: RetailReportItem,
        entrepreneur: EntrepreneurConfig,
    ) -> CashalotItem:

        if item.vat_tax_id is None:

            raise TaxMappingError(
                f"row={item.row_num}, "
                f"good_id={item.good_id}: "
                f"vatTax is missing"
            )

        tax_group = (
            ReceiptBuilder._resolve_tax_group(
                item.vat_tax_id,
                entrepreneur,
            )
        )

        name = (
            item.print_name.strip()
            if item.print_name
            else ""
        )

        if not name:
            name = (
                f"UNNAMED-{item.good_id}"
            )

        return CashalotItem(
            vendor_code=item.good_id,
            name=name,
            unit_id=item.unit_id,
            quantity=item.quantity,
            price=item.price,
            amount=item.amount,
            discount_amount=item.discount_amount,
            discount_percent=item.discount_percent,
            tax_group=tax_group,
            source_vat_tax_id=(
                item.vat_tax_id
            ),
        )

    @staticmethod
    def build_items(
        report: RetailReport,
        entrepreneur: EntrepreneurConfig,
    ) -> list[CashalotItem]:
            return [
                ReceiptBuilder._build_item(
                    item,
                    entrepreneur,
                )
                for item in report.items
            ]