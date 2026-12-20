
from sqlalchemy.orm import Session
from sqlalchemy import select

from .models import Compte, TypeCompte, StatutCompte

from app.core.repositories.base_repository import BaseRepository
from app.core.pagination import PaginationParams

class CompteRepository(BaseRepository[Compte]):

      def __init__(self, session: Session):
            super().__init__(Compte, session)

      def get_by_numero(self, numero_compte: str) -> Compte | None:

            statement = select(Compte).where(
                  Compte.numero_compte == numero_compte
            )

            return self.session.scalar(statement)

      def get_by_user_id(self, user_id: int) -> list[Compte]:

            statement = select(Compte).where(
                  Compte.id_user == user_id
            )

            return self.session.scalars(statement).all()

      def get_by_user_and_type(
            self,
            user_id: int,
            type_compte: TypeCompte
      ) -> Compte | None:

            statement = select(Compte).where(
                  Compte.id_user == user_id,
                  Compte.type_compte == type_compte
            )

            return self.session.scalar(statement)

      def get_all(self,  pagination : PaginationParams) -> list[Compte]:

            statement = select(Compte)
            if pagination:
                  statement = (select(Compte)
                              .offset(pagination.offset)
                              .limit(pagination.size)
                        )

            return self.session.scalars(statement).all()

      def get_by_id_for_update(self, compte_id: int) -> Compte | None:
            statement = (
                  select(Compte)
                  .where(Compte.id == compte_id)
                  .with_for_update()
            )

            return self.session.scalar(statement)
