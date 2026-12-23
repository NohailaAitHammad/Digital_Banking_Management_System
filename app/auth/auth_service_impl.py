#logique 

from .auth_schemas import Token
from app.modules.users.schemas import UserCreate, UserLogin, UserResponse

from app.modules.users.repository import UserRepository
from app.modules.users.exceptions import UserAlreadyExistsException, UserEmailNotFoundException, UserNotActiveException, UserNotFoundException, UserNotAuthorized, UnauthourizedUser
from app.modules.roles.service import RoleService
from app.core.security import hash_password, verifiy_password
from app.modules.users.mapper import UserMapper
from .auth_service import AuthService
from app.modules.users.models import User, StatusUser
from app.core.pagination import PaginationParams
from datetime import timedelta, datetime, timezone
import jwt
from app.core.config import settings
from app.modules.roles.models import RoleName
from .auth_mapper import AuthMapper
from fastapi import HTTPException
from .auht_exception import InvalidTokenException, TokenExpiredException

SECRET_KEY ='4aecdcfd48d731ddab158b8ff0655fb633eafa627b1ea4fbbacbd4e58bb5fa61'
ALGORITHM = 'HS256'

class AuthServiceImpl(AuthService):

      def __init__(self, repository : UserRepository, service : RoleService):
            self.repository = repository
            self.service = service

      def get_by_id(self, entity_id):
            return super().get_by_id(entity_id)

      def create_user(self, user_data, role_name):
            user = self.repository.get_by_email(user_data.email)
            
            if user:
                  # logger.exception("Failed to create user")
                  raise UserAlreadyExistsException(user_data.email)

            hashed_password = hash_password(user_data.password)

            status = StatusUser.ACTIF

            role = self.service.get_role_by_name(role_name)

            user = UserMapper.to_model(
                  user_data=user_data,
                  hashed_password=hashed_password,
                  status=status,
                  role_id=role.id
            )
            self.repository.create(user)

            self.repository.session.commit()

            # logger.info("User created successfully. ID: %s", user.id)

            return UserMapper.to_response(user)

      def logging_for_access_token(self, form_data):

            user = self.check_user(form_data.email, form_data.password)

            if not user:
                  raise UserNotAuthorized()
            
            # if user.status != StatusUser.ACTIF:
            #       raise UserNotActiveException()
            
            access_token = self.create_access_token(user)
            refresh_token = self.create_refresh_token(user)

            return AuthMapper.to_token_response(access_token, refresh_token)


      def check_user(self, email, password):
            user = self.repository.get_by_email(email)

            if not user:
                  return False
            if not verifiy_password(password, user.password):
                  return False
            
            return user

      def create_token(self, user, token_type : str,expires_delta : timedelta):

            now = datetime.now(timezone.utc)

            payload = {
                  "sub": str(user.email),
                  "id": user.id,
                  "role": user.role.name.value,
                  "token_type": token_type,
                  # "iat": int(now.timestamp()),
                  "exp": int((now + expires_delta).timestamp())
            }

            return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

      def create_access_token(self,user):
      
            return self.create_token(user, "access", timedelta(days=1))

      def create_refresh_token(self,user):

            return self.create_token(user, "refresh", timedelta(days=7))

      def refresh_access_token(self, refresh_token : str):
            try:
                  payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])

            except jwt.InvalidTokenError:
                  raise UserNotAuthorized()

            if payload.get('token_type') != 'refresh':
                  raise UserNotAuthorized()
            
            user = self.repository.get_by_id(payload.get('id'))

            if not user:      
                  raise UserNotFoundException(payload.get('id'))
            
            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            new_access_token = self.create_access_token(user)

            return AuthMapper.to_acces_token_response(new_access_token)


      def get_current_user(self, token : str):
            # credentials_err = HTTPException(
            #       status_code=401,
            #       detail="Could not valide credentials",
            #       headers={"WWW-Authenticate" : "Bearer"}
            # )

            try:
                  payload= jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

            # except jwt.PyJWTError:
            #       raise credentials_err
            except jwt.ExpiredSignatureError:
                  raise TokenExpiredException()
            except jwt.InvalidTokenError:
                  raise InvalidTokenException()

            if payload.get('token_type') != 'access':
                  raise InvalidTokenException()
            
            user = self.repository.get_by_id(payload.get('id'))
            if not user:
                  raise UserNotFoundException(payload.get('id'))
            
            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            return UserMapper.to_response(user)

      def check_user_role(self, current_user, allowed_roles) -> UserResponse: 

            user_role = current_user.role.name.value

            if user_role not in allowed_roles:
                  raise UnauthourizedUser()

            return current_user