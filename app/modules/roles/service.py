#Définir le contrat (interface) des opérations métier.
from abc import abstractmethod

from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.service.base_service import BaseService

from .models import Role, RoleName
from .schemas import RoleCreate, RoleResponse


class RoleService(BaseService[Role]):

      @abstractmethod
      def create_role(self, role_data: RoleCreate) -> RoleResponse:
            pass

      @abstractmethod
      def get_role_by_name(self, name : str) -> RoleResponse:
                  pass

      @abstractmethod
      def get_all_roles(self, pagination : PaginationParams) -> PaginatedResponse[RoleResponse]:
            pass
