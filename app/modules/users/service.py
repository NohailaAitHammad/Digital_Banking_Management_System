from .schemas import UserResponse, UserCreate,UserUpdate
from abc import abstractmethod
from app.core.service.base_service import BaseService
from .models import User
from app.core.pagination import PaginationParams


class UserService(BaseService[User]):

      @abstractmethod
      def create_user(self, user_data : UserCreate, role_name : str) -> UserResponse:
            pass

      @abstractmethod
      def get_user_by_email(self, email : str) -> UserResponse : 
            pass

      @abstractmethod
      def get_all_users(self, pagination :PaginationParams) -> list[UserResponse]:
            pass

      @abstractmethod
      def update_user(self,user_id, user_data : UserUpdate) -> UserResponse:
            pass

      @abstractmethod
      def block_user(self, user_id : int) -> None:
            pass

      @abstractmethod
      def unblock_user(self, user_id: int) -> UserResponse:
            pass

      @abstractmethod
      def search_users(self, query: str) -> list[UserResponse]:
            pass

      @abstractmethod
      def get(self):
            pass
