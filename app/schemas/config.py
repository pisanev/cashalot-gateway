from enum import StrEnum

from pydantic import BaseModel, ConfigDict, field_validator


class PaymentType(StrEnum):
    CASH = "cash"
    CARD = "card"
    CREDIT = "credit"
    PREPAYMENT = "prepayment"


class CertificateConfig(BaseModel):
    path: str
    password_env: str


class CashalotInstanceConfig(BaseModel):
    directory: str
    certificate: CertificateConfig


class CashierConfig(BaseModel):
    code: str
    name: str


class TaxSystemConfig(BaseModel):
    vat_enabled: bool = False


class PaymentAccountConfig(BaseModel):
    type: PaymentType
    name: str


class EntrepreneurConfig(BaseModel):

    model_config = ConfigDict(
        extra="forbid"
    )

    name: str

    fiscal_number_rro: str

    tax_system: TaxSystemConfig

    cashier: CashierConfig

    cashalot: CashalotInstanceConfig

    payments: dict[
        str,
        PaymentAccountConfig,
    ]

    tax_mapping: dict[
        str,
        str,
    ]

    @field_validator("payments")
    @classmethod
    def validate_payments(
        cls,
        value,
    ):
        if not value:
            raise ValueError(
                "At least one payment account must be configured"
            )

        return value

    @field_validator("tax_mapping")
    @classmethod
    def validate_tax_mapping(
        cls,
        value,
    ):
        if not value:
            raise ValueError(
                "At least one tax mapping must be configured"
            )

        for tax_id, tax_group in value.items():

            if not tax_group:
                raise ValueError(
                    f"Empty tax group for vatTax={tax_id}"
                )

            tax_group = tax_group.strip().upper()

            if len(tax_group) != 1:
                raise ValueError(
                    f"Invalid tax group "
                    f"'{tax_group}' "
                    f"for vatTax={tax_id}"
                )

        return value


class EntrepreneursConfig(BaseModel):
    entrepreneurs: dict[
        str,
        EntrepreneurConfig,
    ]

    @field_validator("entrepreneurs")
    @classmethod
    def validate_entrepreneurs(
        cls,
        value,
    ):

        if not value:
            raise ValueError(
                "At least one entrepreneur "
                "must be configured"
            )

        return value