#Contenir les opérations d'accès à la base : créer, rechercher, récupérer les rôles.

from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import select
from .models import Role, RoleName
from app.core.repositories.base_repository import BaseRepository

class RoleRepository(BaseRepository[Role]):
      def __init__(self, session: Session):
            super().__init__(Role, session)


      def get_by_name(self, name : RoleName) -> Optional[Role]:
                  statement =  select(Role).where(Role.name == name)
                  return self.session.scalars(statement).first()
