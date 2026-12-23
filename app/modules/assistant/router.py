from fastapi import APIRouter, Depends
from app.auth.auth_dependencies import get_current_user
from .dependencies import get_assistant_service
from .schemas import AssistantResponse, AssistantRequest
from .service import AssistantService

router = APIRouter(
      prefix="/assistant",
      tags=['assistant'],
      dependencies=[Depends(get_current_user)]
)

@router.post("/ask", status_code=200)
def ask_question_assistant(question : AssistantRequest, service : AssistantService = Depends(get_assistant_service)) -> AssistantResponse :
      return service.ask_question(question=question)