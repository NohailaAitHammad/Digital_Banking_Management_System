from abc import ABC, abstractmethod

from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.users.schemas import UserResponse

from .schemas import CompteCreate, CompteResponse


class CompteService(ABC):
      @abstractmethod
      def create_compte(
            self, compte_data: CompteCreate, current_user: UserResponse
      ) -> CompteResponse:
            pass

      @abstractmethod
      def get_compte_by_id(
            self, compte_id: int, current_user: UserResponse
      ) -> CompteResponse:
            pass

      @abstractmethod
      def get_compte_by_numero(
            self, numero_compte: str, current_user: UserResponse
      ) -> CompteResponse:
            pass

      @abstractmethod
      def get_comptes_by_user(
            self, user_id: int, current_user: UserResponse
      ) -> list[CompteResponse]:
            pass

      @abstractmethod
      def get_all_comptes(
            self, pagination: PaginationParams, current_user: UserResponse
      ) -> PaginatedResponse[CompteResponse]:
            pass

      @abstractmethod
      def block_compte(
            self, compte_id: int, current_user: UserResponse
      ) -> CompteResponse:
            pass

      @abstractmethod
      def unblock_compte(
            self, compte_id: int, current_user: UserResponse
      ) -> CompteResponse:
            pass
