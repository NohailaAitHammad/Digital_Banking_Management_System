#logique 

from collections.abc import Iterable
from datetime import timedelta

from app.core.config import settings
from app.core.logger import get_logger
from app.core.security import hash_password, verifiy_password
from app.modules.roles.models import RoleName
from app.modules.roles.service import RoleService
from app.modules.users.exceptions import (
      UserAlreadyExistsException,
      UserNotActiveException,
)
from app.modules.users.mapper import UserMapper
from app.modules.users.models import StatusUser, User
from app.modules.users.schemas import UserCreate, UserLogin, UserResponse

from .auht_exception import (
      InsufficientRoleException,
      InvalidCredentialsException,
      InvalidTokenException,
)
from .auth_handler import TokenType, create_token, decode_token
from .auth_mapper import AuthMapper
from .auth_repository import AuthRepository
from .auth_schemas import AccessTokenResponse, Token
from .auth_service import AuthService

logger = get_logger(__name__)

class AuthServiceImpl(AuthService):

      def __init__(self, repository : AuthRepository, role_service: RoleService):
            self.repository = repository
            self.role_service = role_service

      def get_by_id(self, entity_id : int) -> UserResponse:
            user = self.repository.get_by_id(entity_id)

            if user is  None:
                  raise InvalidTokenException()
      
            return UserMapper.to_response(user)

      def create_user(
            self, user_data: UserCreate, role_name: RoleName
      ) -> UserResponse:
            
            if role_name not in (RoleName.CLIENT, RoleName.GESTIONNAIRE):

                  raise InsufficientRoleException()

            user = self.repository.get_by_email(user_data.email)
            
            if user:
                  # logger.exception("Failed to create user")
                  raise UserAlreadyExistsException(user_data.email)

            if self.repository.get_by_email(user_data.email) is not None:
                  raise UserAlreadyExistsException(user_data.email)

            role = self.role_service.get_role_by_name(role_name)
            
            user = UserMapper.to_model(
                  user_data=user_data,
                  hashed_password=hash_password(user_data.password),
                  status=StatusUser.ACTIF,
                  role_id=role.id
            )

            self.repository.create(user)

            self.repository.session.commit()
            self.repository.session.refresh(user)
            
            logger.info("User created successfully. ID: %s", user.id)

            return UserMapper.to_response(user)

      def login(self, form_data: UserLogin) -> Token:
            user = self.repository.get_by_email(form_data.email)

            if user is None or not verifiy_password(form_data.password, user.password):
                  raise InvalidCredentialsException()

            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            return AuthMapper.to_token_response(
                  access_token=self._create_token(user, "access"),
                  refresh_token=self._create_token(user, "refresh"),
            )

      def refresh_access_token(self, refresh_token: str) -> AccessTokenResponse:

            payload = decode_token(refresh_token, expected_type="refresh")

            user = self.repository.get_by_id(payload["id"])
            if user is None:
                  raise InvalidTokenException()

            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            return AuthMapper.to_access_token_response(
                  self._create_token(user, "access")
            )

      def get_current_user(self, access_token: str) -> UserResponse:
            payload = decode_token(access_token, expected_type="access")

            user = self.repository.get_by_id(payload["id"])
            if user is None:
                  # Token valide mais compte supprimé : 401, pas 404.
                  raise InvalidTokenException()

            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            return UserMapper.to_response(user)

      def check_user_role(
            self,
            current_user: UserResponse,
            allowed_roles: Iterable[RoleName],
      ) -> UserResponse:
            allowed = {
                  role if isinstance(role, RoleName) else RoleName(role)
                  for role in allowed_roles
            }
            if current_user.role.name not in allowed:
                  raise InsufficientRoleException()
            return current_user

      def _create_token(self, user: User, token_type: TokenType) -> str:
            if token_type == "access":
                  expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
            else:
                  expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

            return create_token(
                  user_id=user.id,
                  email=user.email,
                  role=user.role.name.value,
                  token_type=token_type,
                  expires_delta=expires_delta,
            )