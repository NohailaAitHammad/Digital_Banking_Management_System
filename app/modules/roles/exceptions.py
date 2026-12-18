#Définir les exceptions spécifiques au module.
from app.core.exceptions import AppException

class RoleNotFoundException(AppException):
      def __init__(self, role_id ):
            self.role_id = role_id
            super().__init__(
                  message=f"Role with ID {role_id} not found.",
                  status_code=404
            )

class RoleAlreadyExistsException(AppException):

      def __init__(self, role_name : str):
            self.role_name = role_name
            super().__init__(
                  message=f"Role '{role_name}' already exists",
                  status_code=409
            )


class RoleNameNotFoundException(AppException):
      def __init__(self, role_name : str ):
                  self.role_name = role_name
                  super().__init__(
                        message=f"Role with Name {role_name} not found.",
                        status_code=404
                  )