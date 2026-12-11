from enum import StrEnum


class FiscalStatus(StrEnum):

    PENDING = "pending"

    PROCESSING = "processing"

    FISCALIZED = "fiscalized"

    OFFLINE = "offline"

    FAILED = "failed"

    CANCELLED = "cancelled"


class DilovodDocumentType(StrEnum):

    RETAIL_REPORT = (
        "documents.retailReport"
    )

    SALE_RETURN = (
        "documents.saleReturn"
    )


class FiscalOperationType(StrEnum):

    SALE = "sale"

    RETURN = "return"


class FailureType(StrEnum):

    DATA = "data"

    TECHNICAL = "technical"

    # Как распределяются ошибки
    # DATA
    #   Кассир может исправить документ.
    #   Например:
    #   qty <= 0
    #   price < 0
    #   табличная часть пустая
    #   нет оплат
    #   сумма оплат не совпадает
    #   нет vatTax
    #       ↓
    # failure_type = DATA
    #
    # TECHNICAL
    #   Пользователь исправить не может.
    #   Например:
    #   TaxMappingError
    #   PaymentMappingError
    #   ошибка сертификата
    #   ошибка Cashalot
    #   не найден ФОП
    #       ↓
    # failure_type = TECHNICAL