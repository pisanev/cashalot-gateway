from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class RetailReportItem(BaseModel):

    row_num: int

    good_id: str

    unit_id: str

    quantity: Decimal

    price: Decimal

    amount: Decimal

    discount_amount: Decimal = Decimal("0")

    discount_percent: Decimal = Decimal("0")

    vat_amount: Decimal = Decimal("0")

    vat_tax_id: str | None = None

    print_name: str = ""


class RetailReportPayment(BaseModel):

    cash_account: str

    amount: Decimal


class RetailReportHeader(BaseModel):

    id: str

    date: datetime

    number: str

    business_id: str = Field(
        alias="business"
    )

    firm_id: str = Field(
        alias="firm"
    )

    storage_id: str = Field(
        alias="storage"
    )

    amount: Decimal = Field(
        alias="amountCur"
    )

    cash_amount: Decimal = Field(
        default=Decimal("0"),
        alias="cashAmount",
    )

    change_amount: Decimal = Field(
        default=Decimal("0"),
        alias="changeAmount",
    )

    remark: str = ""

    model_config = ConfigDict(populate_by_name=True)


class RetailReport(BaseModel):

    header: RetailReportHeader

    items: list[RetailReportItem]

    payments: list[RetailReportPayment]

    @property
    def document_id(self) -> str:
        return self.header.id

    @property
    def entrepreneur_id(self) -> str:
        return self.header.business_id

    @property
    def total_amount(self) -> Decimal:
        return self.header.amount
