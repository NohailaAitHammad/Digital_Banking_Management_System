#Définir le contrat (interface) des opérations métier.
from .schemas import RoleCreate, RoleResponse
from abc import ABC, abstractmethod
from app.core.service.base_service import BaseService
from .models import Role
from app.core.pagination import PaginationParams
class RoleService(BaseService[Role]):

      @abstractmethod
      def create_role(self, role_data: RoleCreate) -> RoleResponse:
            pass

      # @abstractmethod
      # def get_role_by_id(self, role_id : int) -> RoleResponse:
      #       pass
      @abstractmethod
      def get_role_by_name(self, name : str) -> RoleResponse:
                  pass

      @abstractmethod
      def get_all_roles(self, pagination : PaginationParams) -> list[RoleResponse]:
            pass
