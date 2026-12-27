from app.core.exceptions import AppException

class InvalidCredentialsException(AppException):
      def __init__(self):
            super().__init__(
                  message="Email ou password incorrect.",
                  status_code=401,
            )

class TokenExpiredException(AppException):
      def __init__(self):
            super().__init__(
                  message="The token has expired. Please log in again.",
                  status_code=401
            )

class InvalidTokenException(AppException):
      def __init__(self):
            super().__init__(
                  message="Invalid or inappropriate token.",
                  status_code=401,
            )


class MissingTokenException(AppException):
      def __init__(self):
            super().__init__(
                  message="Missing access token (Authorization: Bearer <token> header).",
                  status_code=401,
            )


class InsufficientRoleException(AppException):
      def __init__(self):
            super().__init__(
                  message="You do not have the role required for this operation.",
                  status_code=403
            )



