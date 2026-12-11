class FiscalizationError(Exception):
    pass


class TaxMappingError(
    FiscalizationError,
):
    pass


class PaymentMappingError(
    FiscalizationError,
):
    pass


class DilovodError(
    FiscalizationError,
):
    pass


class CashalotError(
    FiscalizationError,
):
    pass


class FiscalDocumentError(
    FiscalizationError,
):
    pass


class InvalidStatusTransitionError(
    FiscalizationError,
):
    pass


class RetryNotAllowedError(
    FiscalizationError,
):
    pass


class FailurePersistenceError(
    FiscalizationError,
):
    """
    Could not persist FAILED state.
    """

    def __init__(
        self,
        message: str,
        original_exception: Exception,
        original_traceback: str,
    ):

        super().__init__(message)

        self.original_exception = (
            original_exception
        )

        self.original_traceback = (
            original_traceback
        )


class OriginalFiscalizationError(
    FiscalizationError,
):
    """
    Original fiscalization error
    with preserved traceback.
    """

    def __init__(
        self,
        original_exception: Exception,
        original_traceback: str,
    ):

        super().__init__(
            str(original_exception)
        )

        self.original_exception = (
            original_exception
        )

        self.original_traceback = (
            original_traceback
        )