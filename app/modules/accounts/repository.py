from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.pagination import PaginationParams
from app.core.repositories.base_repository import BaseRepository

from .models import Compte, TypeCompte


class CompteRepository(BaseRepository[Compte]):
      def __init__(self, session: Session):
            super().__init__(Compte, session)

      def get_by_numero(self, numero_compte: str) -> Compte | None:
            statement = select(Compte).where(
                  Compte.numero_compte == numero_compte
            )
            return self.session.scalar(statement)

      def get_by_user_id(self, user_id: int) -> list[Compte]:
            statement = select(Compte).where(Compte.id_user == user_id)
            return list(self.session.scalars(statement).all())

      def get_page_by_user_id(
            self, user_id: int, pagination: PaginationParams
      ) -> list[Compte]:
            statement = (
                  select(Compte)
                  .where(Compte.id_user == user_id)
                  .offset(pagination.offset)
                  .limit(pagination.size)
            )
            return list(self.session.scalars(statement).all())

      def count_by_user_id(self, user_id: int) -> int:
            statement = (
                  select(func.count())
                  .select_from(Compte)
                  .where(Compte.id_user == user_id)
            )
            return self.session.scalar(statement) or 0

      def get_by_user_and_type(
            self, user_id: int, type_compte: TypeCompte
      ) -> Compte | None:
            statement = select(Compte).where(
                  Compte.id_user == user_id,
                  Compte.type_compte == type_compte,
            )
            return self.session.scalar(statement)

      def get_by_id_for_update(self, compte_id: int) -> Compte | None:
            statement = (
                  select(Compte)
                  .where(Compte.id == compte_id)
                  .with_for_update()
            )
            return self.session.scalar(statement)
