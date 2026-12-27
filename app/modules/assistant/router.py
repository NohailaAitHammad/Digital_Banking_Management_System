from fastapi import APIRouter, Depends, status

from app.auth.auth_dependencies import require_roles
from app.modules.roles.models import RoleName

from .dependencies import get_assistant_service
from .schemas import AssistantRequest, AssistantResponse
from .service import AssistantService

router = APIRouter(
      prefix="/assistant",
      tags=["assistant"],
      dependencies=[
            Depends(
                  require_roles(
                  RoleName.CLIENT,
                  RoleName.GESTIONNAIRE,
                  RoleName.ADMIN,
                  )
            )
      ],
)

@router.post(
      "/ask",
      status_code=status.HTTP_200_OK,
      response_model=AssistantResponse,
)
def ask_question(
      question: AssistantRequest,
      service: AssistantService = Depends(get_assistant_service),
) -> AssistantResponse:
      return service.ask_question_without_stream(question=question)


@router.post(
      "/ask/stream",
      status_code=status.HTTP_200_OK,
      response_model=AssistantResponse,
)
def ask_question_stream(
      question: AssistantRequest,
      service: AssistantService = Depends(get_assistant_service),
) -> AssistantResponse:
      return service.ask_question_with_stream(question=question)
