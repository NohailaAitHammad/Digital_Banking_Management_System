from fastapi import Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from .auth_handler import decode_token
from .auht_exception import MissingTokenException

class JWTBearer(HTTPBearer):
      def __init__(self, *,  auto_error = True):
            super(JWTBearer, self).__init__( auto_error=auto_error)

      async def __call__(self, request: Request):
            credentials : HTTPAuthorizationCredentials | None = await super().__call__(request)

            if credentials is None or credentials.scheme.lower() != "bearer":
                  raise MissingTokenException()

            decode_token(credentials.credentials, expected_type="access")

            return credentials.credentials

      # def verifiy_jwt(self, jwtoken : str) -> bool:
      #       isTokenValid : bool = False

      #       try :
      #             payload = decode_jwt(jwtoken)
      #       except:
      #             payload = None
      #       if payload:
      #             isTokenValid = True

      #       return isTokenValid
