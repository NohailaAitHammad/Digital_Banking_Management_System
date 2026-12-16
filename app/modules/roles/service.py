#Définir le contrat (interface) des opérations métier.
from .schemas import RoleCreate, RoleResponse
from abc import ABC, abstractmethod

class RoleService(ABC):

      @abstractmethod
      def create_role(self, role_data: RoleCreate) -> RoleResponse:
            pass

      @abstractmethod
      def get_role_by_id(self, role_id : int) -> RoleResponse:
            pass
      @abstractmethod
      def get_role_by_name(self, name : str) -> RoleResponse:
                  pass

      @abstractmethod
      def get_all_roles(self) -> list[RoleResponse]:
            pass
