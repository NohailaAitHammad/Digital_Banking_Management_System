from app.core.exceptions import AppException

class TokenExpiredException(AppException):
      def __init__(self):
            super().__init__(
                  message="Access token has expired.",
                  status_code=401
            )


class InvalidTokenException(AppException):
      def __init__(self):
            super().__init__(
                  message="Invalid access token.",
                  status_code=401
            )