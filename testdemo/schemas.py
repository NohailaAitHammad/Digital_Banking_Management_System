from pydantic import BaseModel, Field

class UserBase(BaseModel):
      name : str = Field(min_length=2, max_length=4)
      email : str
      is_active : bool = True

      model_config = {
            "json_schema_extra" : {
                  "examples" : [
                        {
                              "name" : "noha",
                              "id" : 1,
                              "email" : "no@gmail.com"
                        }
                  ]
            }
      }
      #model_validate()

class UserCreate(UserBase):
      pass

class User(UserBase):
      id : int
      class Config:
            orm_mode = True
            