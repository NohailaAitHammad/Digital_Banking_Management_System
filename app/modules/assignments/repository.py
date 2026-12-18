from sqlalchemy.orm import selectinload
from typing import Optional
from sqlalchemy import select, or_
from .models import Assignment
from app.core.repositories.base_repository import BaseRepository
from  app.models import User



class AssignmentRepository(BaseRepository[Assignment]):

      def __init__(self, session):
            super().__init__(Assignment, session)

      def get_by_id(self, assignment_id : int) : 
            statement = (
                  select(Assignment)
                  .options(
                        selectinload(Assignment.client).selectinload(User.role),
                        selectinload(Assignment.gestionnaire).selectinload(User.role)
                  )
                  .where(Assignment.id == assignment_id)
            )
            return self.session.scalar(statement)


      def get_by_client_id(self, client_id : int):
            statement = (
                  select(Assignment)
                  .where(Assignment.client_id == client_id)
            )
            return self.session.scalars(statement).all()

      def get_active__by_client_id(self, client_id : int):
                  statement = (
                        select(Assignment)
                        .where(Assignment.client_id == client_id)
                        .where(Assignment.date_fin.is_(None))
                  )
                  return self.session.scalar(statement)

      def get_by_gestionnaire_id(self, gestionaire_id : int):
                  statement = (
                        select(Assignment)
                        .where(Assignment.gestionnaire_id == gestionaire_id)
                  )
                  return self.session.scalars(statement).all()

      def get_all(self):
            statement = select(Assignment)
            return self.session.scalars(statement).all()

      