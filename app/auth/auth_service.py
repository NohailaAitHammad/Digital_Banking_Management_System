#logique 

from abc import abstractmethod
from collections.abc import Iterable

from app.core.service.base_service import BaseService
from app.modules.users.models import User
from app.modules.roles.models import RoleName
from app.modules.users.schemas import UserCreate, UserLogin, UserResponse

from .auth_schemas import Token, AccessTokenResponse


class AuthService(BaseService[User]):

      @abstractmethod
      # Crée un CLIENT ou un GESTIONNAIRE (réservé à l'ADMIN)
      def create_user(
            self, user_data : UserCreate, role_name : RoleName
      ) -> UserResponse:
            pass

      @abstractmethod
      #Vérifie email + mot de passe et émet access + refresh tokens
      def login(
            self, form_data: UserLogin 
      ) -> Token:
            pass

      @abstractmethod
      #Émet un nouvel access token à partir d'un refresh token valide
      def refresh_access_token(
            self, refresh_token : str
      ) -> AccessTokenResponse:
            pass

      @abstractmethod
      #Résout l'utilisateur d'un access token (bloqué = refusé)
      def get_current_user(
            self, access_token : str
      ) -> UserResponse:
            pass

      @abstractmethod
      #RBAC : lève 403 si le rôle de l'utilisateur n'est pas autorisé
      def check_user_role(
            self,
            current_user: UserResponse, allowed_roles :  Iterable[RoleName]
      ) -> UserResponse:
            pass
