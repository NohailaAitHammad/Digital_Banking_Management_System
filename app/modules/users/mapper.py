from .models import User, StatusUser
from .schemas import UserCreate,UserResponse, UserUpdate

class UserMapper:

      @staticmethod
      def to_model(user_data : UserCreate, hashed_password : str, role_id : int, status : StatusUser) -> User : 
            return User(
                  first_name=user_data.first_name,
                  last_name=user_data.last_name,
                  email=user_data.email,
                  password=hashed_password,
                  status=status,
                  role_id=role_id,
            )

      @staticmethod
      def update_model(user: User, user_data: UserUpdate) -> User:
            updated_user = user_data.model_dump(exclude_unset=True, exclude_none=True)
            for field, value in updated_user.items():
                  setattr(user, field, value)
            return user



      @staticmethod
      def to_response(user : User) -> UserResponse:
            return UserResponse.model_validate(user)

