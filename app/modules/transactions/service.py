from abc import ABC, abstractmethod

from decimal import Decimal

from .schemas import (
      DepotCreate,
      RetraitCreate,
      VirementCreate,
      TransactionResponse,
)
from app.core.pagination import PaginationParams

class TransactionService(ABC):

      @abstractmethod
      def effectuer_depot(
            self,
            depot_data: DepotCreate,
      ) -> TransactionResponse:
            pass

      @abstractmethod
      def effectuer_retrait(
            self,
            retrait_data: RetraitCreate,
      ) -> TransactionResponse:
            pass

      @abstractmethod
      def effectuer_virement(
            self,
            virement_data: VirementCreate,
      ) -> TransactionResponse:
            pass

      @abstractmethod
      def get_history_by_compte(
            self,
            id_compte: int, pagination : PaginationParams
      ) -> list[TransactionResponse]:
            pass