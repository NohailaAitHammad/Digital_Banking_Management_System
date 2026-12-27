from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams
from app.core.repositories.base_repository import BaseRepository

from .models import Depot, Retrait, Transaction, Virement


class TransactionRepository(BaseRepository[Transaction]):
      def __init__(self, session: Session):
            super().__init__(Transaction, session)

      def create_depot(self, depot: Depot) -> Depot:
            self.session.add(depot)
            self.session.flush()
            return depot

      def create_retrait(self, retrait: Retrait) -> Retrait:
            self.session.add(retrait)
            self.session.flush()
            return retrait

      def create_virement(self, virement: Virement) -> Virement:
            self.session.add(virement)
            self.session.flush()
            return virement

      def get_total_retraits_by_compte_and_period(
            self,
            id_compte: int,
            date_debut: datetime,
            date_fin: datetime,
      ) -> Decimal:
            statement = (
                  select(func.coalesce(func.sum(Transaction.montant), 0))
                  .join(Retrait, Retrait.id_transaction == Transaction.id)
                  .where(
                  Retrait.id_compte == id_compte,
                  Transaction.date >= date_debut,
                  Transaction.date < date_fin,
                  )
            )
            total = self.session.scalar(statement) or 0
            return Decimal(str(total))

      @staticmethod
      def _history_statement(id_compte: int):
            return (
                  select(Transaction)
                  .outerjoin(Depot, Depot.id_transaction == Transaction.id)
                  .outerjoin(Retrait, Retrait.id_transaction == Transaction.id)
                  .outerjoin(Virement, Virement.id_transaction == Transaction.id)
                  .where(
                  (Depot.id_compte == id_compte)
                  | (Retrait.id_compte == id_compte)
                  | (Virement.id_compte_source == id_compte)
                  | (Virement.id_compte_destination == id_compte)
                  )
            )

      def get_history_by_compte(
            self,
            id_compte: int,
            pagination: PaginationParams | None = None,
      ) -> list[Transaction]:
            statement = self._history_statement(id_compte).order_by(
                  Transaction.date.desc()
            )
            if pagination:
                  statement = statement.offset(pagination.offset).limit(
                  pagination.size
                  )
            return list(self.session.scalars(statement).unique().all())

      def count_history_by_compte(self, id_compte: int) -> int:
            count_statement = (
                  select(func.count(func.distinct(Transaction.id)))
                  .outerjoin(Depot, Depot.id_transaction == Transaction.id)
                  .outerjoin(Retrait, Retrait.id_transaction == Transaction.id)
                  .outerjoin(Virement, Virement.id_transaction == Transaction.id)
                  .where(
                  (Depot.id_compte == id_compte)
                  | (Retrait.id_compte == id_compte)
                  | (Virement.id_compte_source == id_compte)
                  | (Virement.id_compte_destination == id_compte)
                  )
            )
            return self.session.scalar(count_statement) or 0
