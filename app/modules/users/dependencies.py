from sqlalchemy.orm import Session
from fastapi import Depends
from app.core.database import get_db
from .repository import UserRepository
from .service_impl import UserServiceImpl
from app.modules.roles.service import RoleService
from app.modules.roles.dependencies import get_role_service

def get_user_service(
      db: Session = Depends(get_db),
      service: RoleService = Depends(get_role_service)
):
      repository = UserRepository(db)

      return UserServiceImpl(repository,service)