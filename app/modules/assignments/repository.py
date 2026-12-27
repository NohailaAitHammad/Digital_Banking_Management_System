from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.pagination import PaginationParams
from app.core.repositories.base_repository import BaseRepository
from app.modules.users.models import User

from .models import Assignment



class AssignmentRepository(BaseRepository[Assignment]):
      def __init__(self, session: Session):
            super().__init__(Assignment, session)

      @staticmethod
      def _with_users(statement):
            return statement.options(
                  selectinload(Assignment.client).selectinload(User.role),
                  selectinload(Assignment.gestionnaire).selectinload(User.role),
            )

      def get_by_id(self, assignment_id: int) -> Assignment | None:
            statement = self._with_users(
                  select(Assignment).where(Assignment.id == assignment_id)
            )
            return self.session.scalar(statement)

      def get_by_client_id(self, client_id: int) -> list[Assignment]:
            statement = self._with_users(
                  select(Assignment).where(Assignment.client_id == client_id)
            )
            return list(self.session.scalars(statement).all())

      def get_active__by_client_id(self, client_id: int) -> Assignment | None:
            statement = (
                  select(Assignment)
                  .where(Assignment.client_id == client_id)
                  .where(Assignment.date_fin.is_(None))
            )
            return self.session.scalar(statement)

      def get_by_gestionnaire_id(
            self, gestionnaire_id: int
      ) -> list[Assignment]:
            statement = self._with_users(
                  select(Assignment).where(
                  Assignment.gestionnaire_id == gestionnaire_id
                  )
            )
            return list(self.session.scalars(statement).all())

      def get_all(
            self, pagination: PaginationParams | None = None
      ) -> list[Assignment]:
            statement = self._with_users(select(Assignment))
            if pagination:
                  statement = statement.offset(pagination.offset).limit(
                  pagination.size
                  )
            return list(self.session.scalars(statement).all())

      def get_page_filtered(
            self,
            pagination: PaginationParams,
            *,
            client_id: int | None = None,
            gestionnaire_id: int | None = None,
      ) -> list[Assignment]:
            statement = self._with_users(select(Assignment))
            if client_id is not None:
                  statement = statement.where(Assignment.client_id == client_id)
            if gestionnaire_id is not None:
                  statement = statement.where(
                  Assignment.gestionnaire_id == gestionnaire_id
                  )
            statement = statement.offset(pagination.offset).limit(pagination.size)
            return list(self.session.scalars(statement).all())

      def count_filtered(
            self,
            *,
            client_id: int | None = None,
            gestionnaire_id: int | None = None,
      ) -> int:
            statement = select(func.count()).select_from(Assignment)
            if client_id is not None:
                  statement = statement.where(Assignment.client_id == client_id)
            if gestionnaire_id is not None:
                  statement = statement.where(
                  Assignment.gestionnaire_id == gestionnaire_id
                  )
            return self.session.scalar(statement) or 0
