from .schemas import UserResponse, UserUpdate, UserCreate
from .repository import UserRepository
from .mapper import UserMapper
from .service import UserService
from .exceptions import UserNotFoundException, UserNotActiveException, UserAlreadyExistsException, UserEmailNotFoundException
from .models import StatusUser
from app.core.security import hash_password
from app.modules.roles.service import RoleService
from app.core.pagination import PaginationParams
from app.core.logger import get_logger

logger = get_logger(__name__)

class UserServiceImpl(UserService):

      def __init__(self, repository : UserRepository, service : RoleService):
            self.repository = repository
            self.service = service

      def create_user(self, user_data : UserCreate, role_name):
            logger.info("Starting user creation")

            user = self.repository.get_by_email(user_data.email)

            if user:
                  logger.exception("Failed to create user")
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

            logger.info("User created successfully. ID: %s", user.id)

            return UserMapper.to_response(user)

      def get_by_id(self, user_id) -> UserResponse:
            user= self.repository.get_by_id(user_id)

            if user is None:
                  raise UserNotFoundException(user_id)
            return UserMapper.to_response(user)
            

      def get_user_by_email(self, email):
            user= self.repository.get_by_email(email)
            
            if user is None:
                  raise UserEmailNotFoundException(email)
            return UserMapper.to_response(user)
      

      def update_user(self,user_id, user_data):
            user = self.repository.get_by_id(user_id)
            email_check = self.repository.get_by_email(user_data.email)

            if user is None:
                  raise UserNotFoundException(user_id)
            # if email_check is None:
            #       raise UserEmailNotFoundException(email_check.email)

            UserMapper.update_model(user, user_data)

            self.repository.update(user)

            self.repository.session.commit()

            return UserMapper.to_response(user)


      def block_user(self, user_id : int):
            user = self.repository.get_by_id(int(user_id))

            if  user is None:
                  raise UserNotFoundException()
            user.status = StatusUser.BLOQUE
            self.repository.update(user)
            self.repository.session.commit()
            return UserMapper.to_response(user)
      
      
      def unblock_user(self, user_id : int):
            user = self.repository.get_by_id(int(user_id))

            if user is None:
                  raise UserNotFoundException()

            user.status = StatusUser.ACTIF

            self.repository.update(user)
            self.repository.session.commit()

            return UserMapper.to_response(user)

      def get_all_users(self, pagination :PaginationParams ):
            users = self.repository.get_all(pagination)
            totals = self.repository.count_all()

            items=  [UserMapper.to_response(user) for user in users]

            return {
                  "items" : items,
                  "total" : totals,
                  "page" : pagination.page,
                  "size" : pagination.size,
                  "total_pages" : (totals + pagination.size -1) // pagination.size
            }

      def search_users(self, query):
            users = self.repository.search_users(query)

            return [
                  UserMapper.to_response(user) for user in users
            ]

      def get(self):
            return self.repository.get_all(None)