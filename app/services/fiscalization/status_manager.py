# Таблица переходов Статуса документа
# Было       ->      Стало
#
# PENDING    ->      PROCESSING
#
# PROCESSING ->      FISCALIZED
# PROCESSING ->      OFFLINE
# PROCESSING ->      FAILED
# PROCESSING ->      CANCELLED
#
# OFFLINE	 ->      FISCALIZED
# OFFLINE	 ->      FAILED
#
# FAILED	 ->      PROCESSING
# FAILED	 ->      CANCELLED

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


from app.core.enums import (
    FailureType,
    FiscalStatus,
)
from app.core.exceptions import (
    InvalidStatusTransitionError,
)

ALLOWED_STATUS_TRANSITIONS = {
    FiscalStatus.PENDING: {
        FiscalStatus.PROCESSING,
        FiscalStatus.FAILED,
    },
    FiscalStatus.PROCESSING: {
        FiscalStatus.FISCALIZED,
        FiscalStatus.OFFLINE,
        FiscalStatus.FAILED,
        FiscalStatus.CANCELLED,
    },
    FiscalStatus.OFFLINE: {
        FiscalStatus.FISCALIZED,
        FiscalStatus.FAILED,
    },
    FiscalStatus.FAILED: {
        FiscalStatus.PROCESSING,
        FiscalStatus.CANCELLED,
    },
    FiscalStatus.FISCALIZED: set(),
    FiscalStatus.CANCELLED: set(),
}


class StatusManager:

    @staticmethod
    def validate_transition(
        current: FiscalStatus,
        new: FiscalStatus,
    ) -> None:

        allowed = (
            ALLOWED_STATUS_TRANSITIONS[
                current
            ]
        )

        if new not in allowed:

            raise (
                InvalidStatusTransitionError(
                    f"Invalid status transition: "
                    f"{current} -> {new}"
                )
            )

    @staticmethod
    def change_status(
        current: FiscalStatus,
        new: FiscalStatus,
    ) -> FiscalStatus:

        StatusManager.validate_transition(
            current,
            new,
        )

        return new


    @staticmethod
    def can_auto_retry(
        status: FiscalStatus,
        failure_type: FailureType | None,
    ) -> bool:

        return (
            status == FiscalStatus.FAILED
            and failure_type
            == FailureType.DATA
        )

    @staticmethod
    def requires_admin_retry(
        status: FiscalStatus,
        failure_type: FailureType | None,
    ) -> bool:

        return (
            status == FiscalStatus.FAILED
            and failure_type
            == FailureType.TECHNICAL
        )

    @staticmethod
    def is_terminal(
        status: FiscalStatus,
    ) -> bool:

        return status in {
            FiscalStatus.FISCALIZED,
            FiscalStatus.CANCELLED,
        }