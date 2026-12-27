from abc import abstractmethod

from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.service.base_service import BaseService
from app.modules.roles.models import RoleName

from .models import User
from .schemas import UserCreate, UserResponse, UserUpdate


class UserService(BaseService[User]):
      @abstractmethod
      def create_user(
            self, user_data: UserCreate, role_name: RoleName
      ) -> UserResponse:
            pass

      @abstractmethod
      def get_user_by_email(self, email: str) -> UserResponse:
            pass

      @abstractmethod
      def get_all_users(
            self, pagination: PaginationParams
      ) -> PaginatedResponse[UserResponse]:
            pass

      @abstractmethod
      def update_user(
            self, user_id: int, user_data: UserUpdate
      ) -> UserResponse:
            pass

      @abstractmethod
      def block_user(self, user_id: int) -> UserResponse:
            pass

      @abstractmethod
      def unblock_user(self, user_id: int) -> UserResponse:
            pass

      @abstractmethod
      def search_users(self, query: str) -> list[UserResponse]:
            pass
