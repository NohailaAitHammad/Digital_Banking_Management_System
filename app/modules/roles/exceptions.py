#Définir les exceptions spécifiques au module.

class RoleNotFoundException(Exception):
      def __init__(self, role_id):
            self.role_id = role_id
            super().__init__(f"Role with ID {role_id} not found")