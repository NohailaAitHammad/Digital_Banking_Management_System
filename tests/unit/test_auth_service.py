
from datetime import timedelta
from unittest.mock import MagicMock

import jwt
import pytest

from app.auth.auht_exception import (
      InsufficientRoleException,
      InvalidCredentialsException,
      InvalidTokenException,
      TokenExpiredException,
)
from app.auth.auth_handler import create_token
from app.auth.auth_service_impl import AuthServiceImpl
from app.core.config import settings
from app.core.security import hash_password
from app.modules.roles.models import Role, RoleName
from app.modules.users.exceptions import UserNotActiveException
from app.modules.users.models import StatusUser, User
from app.modules.users.schemas import UserCreate, UserLogin

PASSWORD = "MotDePasse123!"
PASSWORD_HASH = hash_password(PASSWORD)


def make_user(role_name=RoleName.CLIENT, status=StatusUser.ACTIF, user_id=1):
      role = Role(id=1, name=role_name)
      return User(
            id=user_id,
            first_name="Nohaila",
            last_name="Test",
            email="client@finbank.ma",
            password=PASSWORD_HASH,
            status=status,
            role_id=role.id,
            role=role,
      )


@pytest.fixture
def repository():
      repo = MagicMock()
      repo.session = MagicMock()
      return repo


@pytest.fixture
def role_service():
      service = MagicMock()
      service.get_role_by_name.return_value = MagicMock(id=3)
      return service


@pytest.fixture
def auth_service(repository, role_service):
      return AuthServiceImpl(repository, role_service)


def decode(token):
      return jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
      )


#  Login 
def test_login_success_returns_access_and_refresh_tokens(
      auth_service, repository
):
      repository.get_by_email.return_value = make_user()

      tokens = auth_service.login(
            UserLogin(email="client@finbank.ma", password=PASSWORD)
      )

      access_payload = decode(tokens.access_token)
      refresh_payload = decode(tokens.refresh_token)
      assert tokens.token_type == "bearer"
      assert access_payload["token_type"] == "access"
      assert refresh_payload["token_type"] == "refresh"
      assert access_payload["role"] == "CLIENT"
      # Durées d'expiration distinctes : refresh plus long que access.
      assert refresh_payload["exp"] > access_payload["exp"]


def test_login_wrong_password_is_rejected(auth_service, repository):
      repository.get_by_email.return_value = make_user()

      with pytest.raises(InvalidCredentialsException) as error:
            auth_service.login(
                  UserLogin(email="client@finbank.ma", password="mauvais")
            )
      assert error.value.status_code == 401


def test_login_unknown_email_is_rejected(auth_service, repository):
      repository.get_by_email.return_value = None

      with pytest.raises(InvalidCredentialsException):
            auth_service.login(
                  UserLogin(email="inconnu@finbank.ma", password=PASSWORD)
            )


def test_login_blocked_user_is_rejected(auth_service, repository):
      repository.get_by_email.return_value = make_user(
            status=StatusUser.BLOQUE
      )

      with pytest.raises(UserNotActiveException) as error:
            auth_service.login(
                  UserLogin(email="client@finbank.ma", password=PASSWORD)
            )
      assert error.value.status_code == 403


#  Refresh
def test_refresh_with_valid_refresh_token(auth_service, repository):
      user = make_user()
      repository.get_by_id.return_value = user
      refresh_token = create_token(
            user_id=user.id,
            email=user.email,
            role="CLIENT",
            token_type="refresh",
            expires_delta=timedelta(days=7),
      )

      response = auth_service.refresh_access_token(refresh_token)

      assert decode(response.access_token)["token_type"] == "access"


def test_refresh_with_access_token_is_rejected(auth_service, repository):
      user = make_user()
      access_token = create_token(
            user_id=user.id,
            email=user.email,
            role="CLIENT",
            token_type="access",
            expires_delta=timedelta(minutes=30),
      )

      with pytest.raises(InvalidTokenException):
            auth_service.refresh_access_token(access_token)


def test_refresh_with_expired_token_is_rejected(auth_service):
      expired_token = create_token(
            user_id=1,
            email="client@finbank.ma",
            role="CLIENT",
            token_type="refresh",
            expires_delta=timedelta(days=-1),
      )

      with pytest.raises(TokenExpiredException) as error:
            auth_service.refresh_access_token(expired_token)
      assert error.value.status_code == 401


def test_refresh_blocked_user_is_rejected(auth_service, repository):
      user = make_user(status=StatusUser.BLOQUE)
      repository.get_by_id.return_value = user
      refresh_token = create_token(
            user_id=user.id,
            email=user.email,
            role="CLIENT",
            token_type="refresh",
            expires_delta=timedelta(days=7),
      )

      with pytest.raises(UserNotActiveException):
            auth_service.refresh_access_token(refresh_token)


#  Utilisateur courant + RBAC
def test_get_current_user_with_refresh_token_is_rejected(auth_service):
      refresh_token = create_token(
            user_id=1,
            email="client@finbank.ma",
            role="CLIENT",
            token_type="refresh",
            expires_delta=timedelta(days=7),
      )

      with pytest.raises(InvalidTokenException):
            auth_service.get_current_user(refresh_token)


def test_get_current_user_blocked_is_rejected(auth_service, repository):
      user = make_user(status=StatusUser.BLOQUE)
      repository.get_by_id.return_value = user
      access_token = create_token(
            user_id=user.id,
            email=user.email,
            role="CLIENT",
            token_type="access",
            expires_delta=timedelta(minutes=30),
      )

      with pytest.raises(UserNotActiveException):
            auth_service.get_current_user(access_token)


def test_check_user_role_allows_expected_role(auth_service, repository):
      user = make_user(role_name=RoleName.GESTIONNAIRE)
      repository.get_by_id.return_value = user
      access_token = create_token(
            user_id=user.id,
            email=user.email,
            role="GESTIONNAIRE",
            token_type="access",
            expires_delta=timedelta(minutes=30),
      )
      current_user = auth_service.get_current_user(access_token)

      assert (
            auth_service.check_user_role(current_user, [RoleName.GESTIONNAIRE])
            == current_user
      )


def test_check_user_role_rejects_other_role(auth_service, repository):
      user = make_user(role_name=RoleName.CLIENT)
      repository.get_by_id.return_value = user
      access_token = create_token(
            user_id=user.id,
            email=user.email,
            role="CLIENT",
            token_type="access",
            expires_delta=timedelta(minutes=30),
      )
      current_user = auth_service.get_current_user(access_token)

      with pytest.raises(InsufficientRoleException) as error:
            auth_service.check_user_role(current_user, [RoleName.ADMIN])
      assert error.value.status_code == 403


#  Création d'utilisateur 
def test_create_user_hashes_password_with_bcrypt(
      auth_service, repository
):
      repository.get_by_email.return_value = None
      created = {}

      def fake_create(user):
            created["user"] = user
            user.id = 42
            user.role = Role(id=3, name=RoleName.CLIENT)

      repository.create.side_effect = fake_create

      auth_service.create_user(
            UserCreate(
                  first_name="Sara",
                  last_name="Test",
                  email="sara@finbank.ma",
                  password=PASSWORD,
            ),
            RoleName.CLIENT,
      )

      assert created["user"].password != PASSWORD
      assert created["user"].password.startswith("$2b$")  # bcrypt


def test_create_admin_via_api_service_is_rejected(auth_service):
      with pytest.raises(InsufficientRoleException):
            auth_service.create_user(
                  UserCreate(
                  first_name="Eve",
                  last_name="Test",
                  email="eve@finbank.ma",
                  password=PASSWORD,
                  ),
                  RoleName.ADMIN,
            )
