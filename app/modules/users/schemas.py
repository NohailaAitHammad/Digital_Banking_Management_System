from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.modules.roles.schemas import RoleResponse

from .models import StatusUser


class UserBase(BaseModel):
      first_name: str = Field(min_length=1, max_length=100)
      last_name: str = Field(min_length=1, max_length=100)
      email: EmailStr


class UserCreate(UserBase):

      password: str = Field(min_length=8, max_length=72)

      @field_validator("password")
      @classmethod
      def _password_max_72_bytes(cls, value: str) -> str:
            if len(value.encode("utf-8")) > 72:
                  raise ValueError("Le mot de passe ne doit pas dépasser 72 octets.")
            return value


class UserUpdate(BaseModel):


      first_name: str | None = Field(default=None, min_length=1, max_length=100)
      last_name: str | None = Field(default=None, min_length=1, max_length=100)
      email: EmailStr | None = None


class UserResponse(UserBase):
      id: int
      status: StatusUser
      role: RoleResponse

      model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
      email: EmailStr
      password: str = Field(min_length=1)
