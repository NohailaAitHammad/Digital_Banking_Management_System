from .auth_schemas import Token, AccessTokenResponse

class AuthMapper:

      @staticmethod
      def to_token_response(access_token : str, refresh_token : str):
            return Token(
                  access_token=access_token,
                  refresh_token=refresh_token,
                  token_type="bearer"
            )

      def to_acces_token_response(new_access_token: str) : 
            return AccessTokenResponse(
            access_token=new_access_token,
            token_type="bearer"
            )