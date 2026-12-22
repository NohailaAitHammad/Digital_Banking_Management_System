from sqlalchemy.orm import Session
from fastapi import Depends
from app.core.database import get_db
from app.modules.users.repository import UserRepository
from .auth_service_impl import AuthServiceImpl
from app.modules.roles.service import RoleService
from app.modules.roles.dependencies import get_role_service

def get_user_service(
      db: Session = Depends(get_db),
      service: RoleService = Depends(get_role_service)
):
      repository = UserRepository(db)

      return AuthServiceImpl(repository,service)
