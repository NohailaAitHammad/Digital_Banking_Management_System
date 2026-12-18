from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db

from app.modules.users.dependencies import get_user_service
from app.modules.users.service import UserService

from app.modules.accounts.repository import CompteRepository

from .repository import TransactionRepository
from .service_impl import TransactionServiceImpl


def get_transaction_service(
      db: Session = Depends(get_db),
      user_service: UserService = Depends(get_user_service),
):

      transaction_repository = TransactionRepository(db)
      compte_repository = CompteRepository(db)

      return TransactionServiceImpl(
            transaction_repository,
            compte_repository,
            user_service,
      )