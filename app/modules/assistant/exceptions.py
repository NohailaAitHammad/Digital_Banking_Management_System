from app.core.exceptions import AppException


class AssistantInvalidQuestionException(AppException):
      def __init__(self):
            super().__init__(
                  message="Your question is invalid or its language is not supported.",
                  status_code=400
            )


class AssistantException(AppException):
      def __init__(self):
            super().__init__(
                  message="An unexpected error occurred in the assistant service.",
                  status_code=500
            )


class AssistantProviderException(AppException):
      def __init__(self):
            super().__init__(
                  message="The AI provider is currently unavailable. Please try again later.",
                  status_code=502
            )


class AssistantProviderTimeoutException(AppException):
      def __init__(self):
            super().__init__(
                  message="The AI provider did not respond in time. Please try again.",
                  status_code=504
            )


class AssistantResponseException(AppException):
      def __init__(self):
            super().__init__(
                  message="The AI provider returned an invalid or empty response.",
                  status_code=502
            )