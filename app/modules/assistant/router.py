from fastapi import APIRouter, Depends
from app.auth.auth_dependencies import get_current_user
from app.modules.assistant.dependencies import get_assistant_service
from app.modules.assistant.schemas import AssistantResponse, AssistantRequest
from app.modules.assistant.service import AssistantService

router = APIRouter(
      prefix="/assistant",
      tags=['assistant'],
      dependencies=[Depends(get_current_user)]
)

@router.post("/ask", status_code=200)
def ask_question_assistant(question : AssistantRequest, service : AssistantService = Depends(get_assistant_service)) -> AssistantResponse :
      return service.ask_question_without_strem(question=question)

@router.post("/ask/stream", status_code=200)
def ask_question_assistant(question : AssistantRequest, service : AssistantService = Depends(get_assistant_service)) -> AssistantResponse :
      return service.ask_question_with_stream(question=question)