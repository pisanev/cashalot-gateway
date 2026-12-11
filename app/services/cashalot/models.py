from decimal import Decimal

from pydantic import BaseModel


class CashalotItem(BaseModel):

    vendor_code: str
    name: str

    unit_id: str

    quantity: Decimal
    price: Decimal
    amount: Decimal

    discount_amount: Decimal
    discount_percent: Decimal

    tax_group: str

    source_vat_tax_id: str


class CashalotPayment(BaseModel):

    cash: Decimal = Decimal("0")

    card: Decimal = Decimal("0")

    credit: Decimal = Decimal("0")

    prepayment: Decimal = Decimal("0")

    @property
    def total_amount(self) -> Decimal:

        return (
            self.cash
            + self.card
            + self.credit
            + self.prepayment
        )


class CashalotReceipt(BaseModel):

    document_id: str

    entrepreneur_id: str

    total_amount: Decimal

    items: list[CashalotItem]

    payment: CashalotPayment