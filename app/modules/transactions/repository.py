from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.repositories.base_repository import BaseRepository
from .models import Transaction, Depot, Retrait, Virement, TypeTransaction
from app.core.pagination import PaginationParams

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

      def get_retraits_by_compte_and_period(
            self,
            id_compte: int,
            date_debut: datetime,
            date_fin: datetime,
      ) -> list[Transaction]:

            statement = (
                  select(Transaction)
                  .join(Retrait, Retrait.id_transaction == Transaction.id)
                  .where(
                  Retrait.id_compte == id_compte,
                  Transaction.date >= date_debut,
                  Transaction.date < date_fin,
                  )
            )

            return self.session.scalars(statement).all()

      def get_total_retraits_by_compte_and_period(
            self,
            id_compte: int,
            date_debut: datetime,
            date_fin: datetime,
      ):

            statement = (
                  select(func.coalesce(func.sum(Transaction.montant), 0))
                  .join(Retrait, Retrait.id_transaction == Transaction.id)
                  .where(
                  Retrait.id_compte == id_compte,
                  Transaction.date >= date_debut,
                  Transaction.date < date_fin,
                  )
            )

            return self.session.scalar(statement)

      def get_history_by_compte(self, id_compte: int,  pagination : PaginationParams|None = None) -> list[Transaction]:

            statement = (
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
                  .order_by(Transaction.date.desc())
            )
            if pagination:
                  statement = (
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
                                    .order_by(Transaction.date.desc())
                                    .offset(pagination.offset)
                                    .limit(pagination.size)
                              )


            return self.session.scalars(statement).all()