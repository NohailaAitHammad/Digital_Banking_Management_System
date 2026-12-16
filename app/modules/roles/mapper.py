#Transformer les objets SQLAlchemy en données adaptées aux Schemas et inversement, si nécessaire.

from .models import Role
from .schemas import RoleCreate, RoleResponse

class RoleMapper:

      @staticmethod
      def to_model(role_data: RoleCreate) -> Role:
            return Role(
                  name=role_data.name
            )

      @staticmethod
      def to_response(role : Role) -> RoleResponse:
            return RoleResponse.model_validate(role)