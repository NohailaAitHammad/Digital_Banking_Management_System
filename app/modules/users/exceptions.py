from app.core.exceptions import AppException


class UserNotFoundException(AppException):

      def __init__(self, user_id: int):
            super().__init__(
                  message=f"User with ID {user_id} not found.",
                  status_code=404,
            )

class UserEmailNotFoundException(AppException):

      def __init__(self, email: str):
            super().__init__(
                  message=f"User with email {email} not found.",
                  status_code=404,
            )     


class UserAlreadyExistsException(AppException):

      def __init__(self, email: str):
            super().__init__(
                  message=f"User with email {email} already exists.",
                  status_code=409,
            )


class UserNotActiveException(AppException):

      def __init__(self):
            super().__init__(
                  message="This user is blocked or inactive.",
                  status_code=403,
            )


class UserNotAuthorized(AppException):
      def __init__(self):
            super().__init__(message="Could not valide user", status_code = 401)

class UnauthourizedUser(AppException):
      def __init__(self):
            super().__init__(message="Unauthorized User", status_code=403)