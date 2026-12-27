from collections.abc import Iterable

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.roles.dependencies import get_role_service
from app.modules.roles.models import RoleName
from app.modules.roles.service import RoleService
from app.modules.users.schemas import UserResponse

from .auth_bearer import JWTBearer
from .auth_repository import AuthRepository
from .auth_service import AuthService
from .auth_service_impl import AuthServiceImpl

_bearer = JWTBearer()


def get_auth_service(
      db: Session = Depends(get_db),
      role_service: RoleService = Depends(get_role_service),
) -> AuthService:
      return AuthServiceImpl(AuthRepository(db), role_service)


def get_current_user(
      access_token: str = Depends(_bearer),
      auth_service: AuthService = Depends(get_auth_service),
) -> UserResponse:

      return auth_service.get_current_user(access_token)


def require_roles(*allowed_roles: RoleName | Iterable[RoleName]):

      roles: list[RoleName] = []
      for role in allowed_roles:
            if isinstance(role, (list, tuple, set)):
                  roles.extend(
                  item if isinstance(item, RoleName) else RoleName(item)
                  for item in role
                  )
            else:
                  roles.append(role if isinstance(role, RoleName) else RoleName(role))

      def role_checker(
            current_user: UserResponse = Depends(get_current_user),
            auth_service: AuthService = Depends(get_auth_service),
      ) -> UserResponse:
            return auth_service.check_user_role(current_user, roles)

      return role_checker
