
from abc import ABC, abstractmethod

from .schemas import CompteCreate, CompteResponse
from app.core.pagination import PaginationParams

class CompteService(ABC):

      @abstractmethod
      def create_compte(self, compte_data: CompteCreate) -> CompteResponse:
            pass

      @abstractmethod
      def get_compte_by_id(self, compte_id: int) -> CompteResponse:
            pass

      @abstractmethod
      def get_compte_by_numero(self, numero_compte: str) -> CompteResponse:
            pass

      @abstractmethod
      def get_comptes_by_user(self, user_id: int) -> list[CompteResponse]:
            pass

      @abstractmethod
      def get_all_comptes(self,  pagination : PaginationParams) -> list[CompteResponse]:
            pass

      @abstractmethod
      def block_compte(self, compte_id: int) -> CompteResponse:
            pass

      @abstractmethod
      def unblock_compte(self, compte_id: int) -> CompteResponse:
            pass
