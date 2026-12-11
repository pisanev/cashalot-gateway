# Назначение:
# преобразование ответа getObject() из Dilovod в наши Pydantic-модели;
# изоляция бизнес-логики от структуры Dilovod;
# единая точка преобразования документов.
#
# Пример использования:
# raw_document = await dilovod_client.get_object(
#     object_id
# )
#
# report = DilovodMapper.to_retail_report(
#     raw_document
# )
#
# report.document_id
# report.entrepreneur_id
# report.total_amount
# report.items
# report.payments
from decimal import Decimal

from pydantic import ValidationError

from app.core.exceptions import (
    DilovodError,
)
from app.schemas.dilovod import (
    RetailReport,
    RetailReportHeader,
    RetailReportItem,
    RetailReportPayment,
)


class DilovodMapper:
    """
    Converts Dilovod API responses
    to internal Pydantic models.
    """

    @staticmethod
    def to_retail_report(
        document: dict,
    ) -> RetailReport:

        try:

            header_data = document["header"]

            table_parts = document[
                "tableParts"
            ]

            goods = table_parts.get(
                "tpGoods",
                [],
            )

            payments = table_parts.get(
                "tpPayment",
                [],
            )

            header = (
                RetailReportHeader.model_validate(
                    header_data
                )
            )

            items = [
                RetailReportItem(
                    row_num=row["rowNum"],
                    good_id=str(row["good"]),
                    unit_id=str(row["unit"]),
                    quantity=row["qty"],
                    price=row["price"],
                    amount=row["amountCur"],
                    discount_amount=row.get(
                        "discount",
                        0,
                    ),
                    discount_percent=row.get(
                        "discountPercent",
                        0,
                    ),
                    vat_amount=row.get(
                        "vatAmount",
                        0,
                    ),
                    vat_tax_id=(str(row["vatTax"]) if row.get("vatTax") else None),
                    print_name=row.get(
                        "printName",
                        "",
                    ),
                )
                for row in goods
            ]

            payment_models = [
                RetailReportPayment(
                    cash_account=str(row["cashAccount"]),
                    amount=row["amountCur"],
                )
                for row in payments
            ]

            return RetailReport(
                header=header,
                items=items,
                payments=payment_models,
            )

        except KeyError as exc:

            raise DilovodError(
                f"Missing required field: {exc}"
            ) from exc

        except ValidationError as exc:

            raise DilovodError(
                "RetailReport validation failed"
            ) from exc

        except Exception as exc:

            raise DilovodError(
                f"Failed to map Dilovod document: {exc}"
            ) from exc



    @staticmethod
    def get_document_id(
        document: RetailReport,
    ) -> str:

        return document.document_id

    @staticmethod
    def get_entrepreneur_id(
        document: RetailReport,
    ) -> str:

        return document.entrepreneur_id

    @staticmethod
    def get_total_amount(
        document: RetailReport,
    ) -> Decimal:

        return document.total_amount