from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db
from .repository import RoleRepository
from .service_impl import RoleServiceImpl


def get_role_service(
      db: Session = Depends(get_db)
):
      repository = RoleRepository(db)

      return RoleServiceImpl(repository)
