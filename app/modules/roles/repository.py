#Contenir les opérations d'accès à la base : créer, rechercher, récupérer les rôles.

from sqlalchemy.orm import Session
from typing import List, Optional
from sqlalchemy import select
from .models import Role, RoleName
from app.core.repositories.base_repository import BaseRepository

class RoleRepository(BaseRepository[Role]):
      def __init__(self, session: Session):
            super().__init__(Role, session)

      # def get_by_id(self, role_id : int) -> Optional[Role]:
      #       statement =  select(Role).where(Role.id == role_id)
      #       return self.session.scalars(statement).first()

      def get_by_name(self, name : RoleName) -> Optional[Role]:
                  statement =  select(Role).where(Role.name == name)
                  return self.session.scalars(statement).first()

      # def get_all(self) -> List[Role]:
      #       statement =  select(Role)
      #       return list(self.session.scalars(statement).all())

      # def add(self, role:Role) -> Role:
      #       self.session.add(role)
      #       return role

      # def update(self, role : Role) -> Role:
      #       return self.session.merge(role)
      
      # def delete(self, role_id: int) -> None:
      #       role = self.get_by_id(role_id)
      #       if role:
      #             self.session.delete(role)
