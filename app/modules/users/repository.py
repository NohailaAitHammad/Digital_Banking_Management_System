from sqlalchemy.orm import Session
from typing import Optional
from sqlalchemy import select
from .models import User
from app.core.repositories.base_repository import BaseRepository

class UserRepository(BaseRepository[User]):

      def __init__(self, session):
            super().__init__(User, session)

      def get_by_email(self, email:str):
            statement = select(User).where(User.email == email)
            return self.session.scalar(statement)
      