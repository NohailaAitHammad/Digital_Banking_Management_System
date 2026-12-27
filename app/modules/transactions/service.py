from abc import ABC, abstractmethod

from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.users.schemas import UserResponse

from .schemas import (
      DepotCreate,
      RetraitCreate,
      TransactionResponse,
      VirementCreate,
)


class TransactionService(ABC):
      @abstractmethod
      def effectuer_depot(
            self, depot_data: DepotCreate, current_user: UserResponse
      ) -> TransactionResponse:
            pass

      @abstractmethod
      def effectuer_retrait(
            self, retrait_data: RetraitCreate, current_user: UserResponse
      ) -> TransactionResponse:
            pass

      @abstractmethod
      def effectuer_virement(
            self, virement_data: VirementCreate, current_user: UserResponse
      ) -> TransactionResponse:
            pass

      @abstractmethod
      def get_history_by_compte(
            self,
            id_compte: int,
            pagination: PaginationParams,
            current_user: UserResponse,
      ) -> PaginatedResponse[TransactionResponse]:
            pass
