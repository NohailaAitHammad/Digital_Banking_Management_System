from pydantic import BaseModel, ConfigDict, Field, EmailStr
from .models import StatusUser
from app.modules.roles.schemas import RoleResponse

class UserBase(BaseModel):
      first_name : str 
      last_name : str
      email : EmailStr

class UserCreate(UserBase):
      password : str | None  =  Field(min_length=8, max_length=128)

class UserUpdate(UserBase):
      first_name : str  | None = None
      last_name : str | None = None
      email : EmailStr | None = None
      status : StatusUser | None = StatusUser.ACTIF

class UserResponse(UserBase):
      id : int
      status : StatusUser
      # role_id: int
      role : RoleResponse
      model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
      email : EmailStr
      password : str



