from fastapi import APIRouter, Depends, Query, status

from app.modules.roles.models import RoleName
from app.modules.users.schemas import UserCreate, UserLogin, UserResponse

from .auth_service import AuthService
from .auth_dependencies import get_auth_service, require_roles
from .auth_schemas import (
      RefreshTokenRequest,
      AccessTokenResponse,
      Token
)

router = APIRouter(
      prefix="/auth",
      tags=['auth']
)


@router.post(
            "/", status_code=status.HTTP_201_CREATED, response_model=UserResponse, dependencies=[Depends(require_roles(RoleName.ADMIN))]
      )

def create_user(
      user_data : UserCreate,
      role_name: RoleName = Query(default=RoleName.CLIENT),
      service : AuthService = Depends(get_auth_service)
) -> UserResponse:

      return service.create_user(user_data, role_name)

@router.post(
            "/login",
            status_code=status.HTTP_200_OK
      )

def login(
      form_data : UserLogin,
      service: AuthService = Depends(get_auth_service)
) -> Token:

      return service.login(form_data)

@router.post(
            "/refresh",
            status_code=status.HTTP_200_OK,
            response_model=AccessTokenResponse
      )

def refresh_token(
      refresh_data : RefreshTokenRequest,
      service: AuthService = Depends(get_auth_service) 
) -> AccessTokenResponse:

      return service.refresh_access_token(refresh_data.refresh_token)