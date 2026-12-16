from pydantic import BaseModel, ConfigDict
from .models import RoleName

#les données qui circulent dans l'API

class RoleBase(BaseModel):
      name : RoleName

class RoleCreate(RoleBase):
      pass

class RoleResponse(RoleBase):
      # id : int

      model_config = ConfigDict(from_attributes=True)
