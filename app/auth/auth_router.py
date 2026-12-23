from datetime import timedelta, datetime
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic  import BaseModel
from sqlalchemy.orm import Session
from starlette import status
from app.core.database import get_db
from app.modules.users.models import User
from app.modules.users.service import UserService
from app.modules.users.schemas import UserCreate, UserLogin
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from .auth_service import AuthService
from .auth_dependencies import get_auth_service
from .auth_schemas import (
      RefreshTokenRequest,
      AccessTokenResponse
)
from fastapi.security import OAuth2PasswordBearer

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")

router = APIRouter(
      prefix="/auth",
      tags=['auth']
)


@router.post("/", status_code=status.HTTP_201_CREATED)

def create_user(user_data : UserCreate, role_name: str = "GESTIONNAIRE", service : AuthService = Depends(get_auth_service)):
      return service.create_user(user_data, role_name)

@router.post("/login", status_code=200)

def logging_for_access_token(form_data : UserLogin, service: AuthService = Depends(get_auth_service)):
      return service.logging_for_access_token(form_data)

@router.post("/refresh")

def refresh_token(refresh_data : RefreshTokenRequest,  service: AuthService = Depends(get_auth_service) ):
      return service.refresh_access_token(refresh_data.refresh_token)


