from pydantic import BaseModel, ConfigDict, Field
from .models import Assignment
from app.modules.users.schemas import UserResponse
from datetime import datetime


class AssignmentBase(BaseModel):
      client_id : int 
      gestionnaire_id : int

class AssignmentCreate(AssignmentBase):
      pass

class AssignmentUpdate(AssignmentBase):
      # client_id : int | None = None
      gestionnaire_id : int | None = None

class AssignmentResponse(AssignmentBase):
      id : int
      date_assignment: datetime
      client : UserResponse
      gestionnaire : UserResponse
      model_config = ConfigDict(from_attributes=True)


