#logique 

from .auth_schemas import Token
from app.modules.users.schemas import UserCreate, UserLogin, UserResponse
from abc import abstractmethod
from app.core.service.base_service import BaseService
from app.modules.users.models import User
from app.core.pagination import PaginationParams
from datetime import timedelta, datetime

class AuthService(BaseService[User]):

      @abstractmethod
      def create_user(self, user_data : UserCreate, role_name : str) -> UserResponse:
            pass

      @abstractmethod
      def logging_for_access_token(self, form_data: UserLogin ) -> Token:
            pass

      @abstractmethod
      def check_user(email, password) -> UserResponse | bool:
            pass

      @abstractmethod
      def create_access_token(self, user):
            pass

      @abstractmethod
      def create_refresh_token(self, user):
            pass
      @abstractmethod
      def create_token(self, user, token_type : str, expires_delta : timedelta):
            pass

      @abstractmethod
      def refresh_access_token(self, refresh_token : str):
            pass

      @abstractmethod
      def get_current_user(token : str):
            pass

      @abstractmethod
      def check_user_role(self, current_user, allowed_roles):
            pass
