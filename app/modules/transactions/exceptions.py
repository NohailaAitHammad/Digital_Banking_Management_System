from app.core.exceptions import AppException


class TransactionNotFoundException(AppException):

      def __init__(self, transaction_id: int):
            super().__init__(
                  message=f"Transaction with ID {transaction_id} not found.",
                  status_code=404,
            )


class MontantInvalideException(AppException):

      def __init__(self):
            super().__init__(
                  message="The amount must be strictly positive.",
                  status_code=400,
            )


class SoldeInsuffisantException(AppException):

      def __init__(self):
            super().__init__(
                  message="Insufficient account balance.",
                  status_code=400,
            )


class PlafondOperationDepasseException(AppException):

      def __init__(self):
            super().__init__(
                  message="The maximum amount per operation has been exceeded.",
                  status_code=400,
            )


class PlafondJournalierDepasseException(AppException):

      def __init__(self):
            super().__init__(
                  message="The daily withdrawal limit has been exceeded.",
                  status_code=400,
            )


class ComptesIdentiquesException(AppException):

      def __init__(self):
            super().__init__(
                  message="The source and destination accounts must be different.",
                  status_code=400,
            )


class VirementEntreClientsDifferentsException(AppException):

      def __init__(self):
            super().__init__(
                  message="Transfers are only allowed between accounts belonging to the same client.",
                  status_code=403,
            )