from app.core.exceptions import AppException


class AssignmentNotFoundException(AppException):

      def __init__(self, assignment_id: int | None):
            super().__init__(
                  message=f"Assignment with ID {assignment_id} not found.",
                  status_code=404,
            )


class AssignmentAlreadyExistsException(AppException):

      def __init__(self):
            super().__init__(
                  message="This client already has an active assignment.",
                  status_code=409,
            )


class RoleNotAuthorizedException(AppException):

      def __init__(self):
            super().__init__(
                  message="The user does not have the required role.",
                  status_code=403,
            )