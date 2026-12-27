from app.core.exceptions import AppException


class CompteNotFoundException(AppException):

      def __init__(self, compte_id: int | None):
            super().__init__(
                  message=f"Account with ID {compte_id} not found.",
                  status_code=404,
            )


class CompteAlreadyExistsException(AppException):

      def __init__(self):
            super().__init__(
                  message="This client already has an account of this type.",
                  status_code=409,
            )


class CompteBlockedException(AppException):

      def __init__(self):
            super().__init__(
                  message="This account is blocked.",
                  status_code=403,
            )


class CompteOwnerNotAuthorizedException(AppException):

      def __init__(self):
            super().__init__(
                  message="You can only access your own accounts.",
                  status_code=403,
            )