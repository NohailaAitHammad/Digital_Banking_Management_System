from app.core.logger import get_logger
from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.security import hash_password
from app.modules.roles.models import RoleName
from app.modules.roles.service import RoleService

from .exceptions import (
      UserAlreadyExistsException,
      UserEmailNotFoundException,
      UserNotFoundException,
)
from .mapper import UserMapper
from .models import StatusUser, User
from .repository import UserRepository
from .schemas import UserCreate, UserResponse, UserUpdate
from .service import UserService

logger = get_logger(__name__)



class UserServiceImpl(UserService):
      def __init__(self, repository: UserRepository, role_service: RoleService):
            self.repository = repository
            self.role_service = role_service

      def create_user(
            self, user_data: UserCreate, role_name: RoleName
      ) -> UserResponse:
            if self.repository.get_by_email(user_data.email) is not None:
                  raise UserAlreadyExistsException(user_data.email)

            role = self.role_service.get_role_by_name(role_name)

            user = UserMapper.to_model(
                  user_data=user_data,
                  hashed_password=hash_password(user_data.password),
                  status=StatusUser.ACTIF,
                  role_id=role.id,
            )
            self.repository.create(user)
            self.repository.session.commit()
            self.repository.session.refresh(user)

            logger.info("User created successfully. ID: %s", user.id)
            return UserMapper.to_response(user)

      def get_by_id(self, user_id: int) -> UserResponse:
            user = self.repository.get_by_id(user_id)
            if user is None:
                  raise UserNotFoundException(user_id)
            return UserMapper.to_response(user)

      def get_user_by_email(self, email: str) -> UserResponse:
            user = self.repository.get_by_email(email)
            if user is None:
                  raise UserEmailNotFoundException(email)
            return UserMapper.to_response(user)

      def update_user(
            self, user_id: int, user_data: UserUpdate
      ) -> UserResponse:
            user = self.repository.get_by_id(user_id)
            if user is None:
                  raise UserNotFoundException(user_id)

            if user_data.email is not None and user_data.email != user.email:
                  existing = self.repository.get_by_email(user_data.email)
                  if existing is not None and existing.id != user.id:
                        raise UserAlreadyExistsException(user_data.email)

            UserMapper.update_model(user, user_data)
            self.repository.update(user)
            self.repository.session.commit()
            self.repository.session.refresh(user)
            return UserMapper.to_response(user)

      def block_user(self, user_id: int) -> UserResponse:
            return self._set_status(user_id, StatusUser.BLOQUE)

      def unblock_user(self, user_id: int) -> UserResponse:
            return self._set_status(user_id, StatusUser.ACTIF)

      def _set_status(self, user_id: int, status: StatusUser) -> UserResponse:
            user: User | None = self.repository.get_by_id(user_id)
            if user is None:
                  raise UserNotFoundException(user_id)
            user.status = status
            self.repository.update(user)
            self.repository.session.commit()
            self.repository.session.refresh(user)
            return UserMapper.to_response(user)

      def get_all_users(
            self, pagination: PaginationParams
      ) -> PaginatedResponse[UserResponse]:
            users = self.repository.get_all(pagination)
            total = self.repository.count_all()
            items = [UserMapper.to_response(user) for user in users]
            return PaginatedResponse.build(items, total, pagination)

      def search_users(self, query: str) -> list[UserResponse]:
            return [
                  UserMapper.to_response(user)
                  for user in self.repository.search_users(query)
            ]