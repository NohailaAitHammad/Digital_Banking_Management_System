from sqlalchemy.orm import Session, selectinload
from typing import Optional
from sqlalchemy import select, or_
from .models import User
from app.core.repositories.base_repository import BaseRepository

class UserRepository(BaseRepository[User]):

      def __init__(self, session):
            super().__init__(User, session)

      def get_by_email(self, email:str):
            statement = (
                  select(User)
                        .options(selectinload(User.role))
                        .where(User.email == email)
                  )
            return self.session.scalar(statement)

      def get_by_id(self, client_id):
            statement = (
                        select(User)
                        .options(selectinload(User.role))
                        .where(User.id == client_id)
            )
            return self.session.scalar(statement)

      def search_users(self, query : str) -> list[User]:
            statement = (select(User)
            .options(selectinload(User.role))
            .where(
            or_(
                  User.first_name.ilike(f"%{query}%"),
                  User.last_name.ilike(f"%{query}%"),
                  User.email.ilike(f"%{query}%"),
            )
            ))

            return self.session.scalars(statement).all()