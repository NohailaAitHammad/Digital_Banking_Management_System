from sqlalchemy.orm import Session
from fastapi import Depends
from app.core.database import get_db
from .repository import AssignmentRepository
from .service_impl import AssignmentServiceImpl
from app.modules.users.service import UserService
from app.modules.users.dependencies import get_user_service

def get_assignment_service(
      db: Session = Depends(get_db),
      service: UserService = Depends(get_user_service)
):
      repository = AssignmentRepository(db)

      return AssignmentServiceImpl(repository,service)