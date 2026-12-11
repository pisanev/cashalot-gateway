from decimal import Decimal

from app.core.exceptions import (
    PaymentMappingError,
)
from app.schemas.config import (
    EntrepreneurConfig,
    PaymentType,
)
from app.schemas.dilovod import (
    RetailReport,
)
from app.services.cashalot.models import (
    CashalotPayment,
)


class PaymentMapper:

    @staticmethod
    def build_payment(
        report: RetailReport,
        entrepreneur: EntrepreneurConfig,
    ) -> CashalotPayment:

        if not report.payments:

            raise PaymentMappingError(
                "Document does not contain payments"
            )

        payment = CashalotPayment()

        for row in report.payments:

            try:

                payment_config = (
                    entrepreneur.payments[
                        row.cash_account
                    ]
                )

            except KeyError as exc:

                raise PaymentMappingError(
                    "Payment mapping is not configured "
                    f"for cashAccount="
                    f"{row.cash_account}"
                ) from exc

            amount = row.amount

            if amount <= Decimal("0"):

                raise PaymentMappingError(
                    f"Invalid payment amount: "
                    f"{amount}"
                )

            payment_type = (
                payment_config.type
            )

            if payment_type == PaymentType.CASH:

                payment.cash += amount

            elif payment_type == PaymentType.CARD:

                payment.card += amount

            elif payment_type == PaymentType.CREDIT:

                payment.credit += amount

            elif (
                payment_type
                == PaymentType.PREPAYMENT
            ):

                payment.prepayment += amount

            else:

                raise PaymentMappingError(
                    f"Unsupported payment type: "
                    f"{payment_type}"
                )

        if payment.total_amount != report.total_amount:

            raise PaymentMappingError(
                "Payment total does not match "
                f"document total. "
                f"Expected={report.total_amount}, "
                f"Actual={payment.total_amount}"
            )

        return payment