from sqlalchemy.orm import Session
from fastapi import Depends, HTTPException
from app.core.database import get_db
from app.modules.users.repository import UserRepository
from .auth_service_impl import AuthServiceImpl
from app.modules.roles.service import RoleService
from app.modules.roles.repository import RoleRepository
from app.modules.roles.dependencies import get_role_service
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.modules.users.exceptions import UnauthourizedUser

def get_auth_service(
      db: Session = Depends(get_db),
      service: RoleService = Depends(get_role_service)
):
      repository = UserRepository(db)

      return AuthServiceImpl(repository,service)



security = HTTPBearer(auto_error=False)



def get_current_user(credentials : HTTPAuthorizationCredentials | None = Depends(security), auth_service : AuthServiceImpl = Depends(get_auth_service)):
      if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(
                  status_code=401,
                  detail="Bearer token required",
                  headers={"WWW-Authenticate" : "Bearer"}
            )
      token = credentials.credentials

      return auth_service.get_current_user(token)


def require_roles(allowed_roles : list[str]):

      def role_checker(current_user = Depends(get_current_user),  auth_service : AuthServiceImpl = Depends(get_auth_service)):

            return auth_service.check_user_role(current_user, allowed_roles)
      
      return role_checker
