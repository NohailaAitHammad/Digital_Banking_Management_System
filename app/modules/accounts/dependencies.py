
from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import get_db

from .repository import CompteRepository
from .service_impl import CompteServiceImpl

from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService


def get_compte_service(
      db: Session = Depends(get_db),
      user_service: UserService = Depends(get_user_service)
):

      repository = CompteRepository(db)

      return CompteServiceImpl(
            repository,
            user_service
      )
