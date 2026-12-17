#Définir les exceptions spécifiques au module.


class RoleNotFoundException(Exception):
      def __init__(self, role_id):
            self.role_id = role_id
            super().__init__(f"Role Not Found")

class RoleAlreadyExistsException(Exception):
      def __init__(self, role_name : str):
            self.role_name = role_name
            super().__init__(
                  f"Role '{role_name}' already exists"
            )