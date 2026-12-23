from pydantic import BaseModel,Field

class AssistantRequest(BaseModel):
      question : str = Field(min_length=2, max_length=2000)

class AssistantResponse(BaseModel):
      answer : str