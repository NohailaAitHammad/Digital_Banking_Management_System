#generation et decodage des jwt
import uuid

from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt

from app.core.config import settings

from .auht_exception import InvalidTokenException, TokenExpiredException

TokenType = Literal["access", "refresh"]

def create_token(
            *,
            user_id : int,
            email : str,
            role : str,
            token_type : str,
            expires_delta : timedelta
      ) -> str:

      now = datetime.now(timezone.utc)

      payload = {
            "sub" : email,
            "id" : user_id,
            "role" : role,
            "token_type" : token_type,
            "iat" : int(now.timestamp()),
            "exp" : int((now + expires_delta).timestamp()),
            "jti" : uuid.uuid4().hex,
      }

      return jwt.encode(
            payload,
            settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
      )


def decode_token(token : str, expected_type : TokenType) -> dict:

      if not token or not isinstance(token, str):
            raise InvalidTokenException()

      try : 
            payload = jwt.decode(
                  token,
                  settings.JWT_SECRET_KEY,
                  algorithms=[settings.JWT_ALGORITHM],
                  options={
                  "require" : ["sub", "id", "token_type", "iat", "exp", "role"]}
            )
      except jwt.ExpiredSignatureError as error:
            raise TokenExpiredException() from error
      except jwt.InvalidTokenError as error:
            raise InvalidTokenException() from error
      
      if payload.get("token_type") != expected_type:
            raise InvalidTokenException()

      if not isinstance(payload.get('id'), int):
            raise InvalidTokenException()
      
      return payload
