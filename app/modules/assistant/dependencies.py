from .service import AssistantService
from .service_impl import AssistantServiceImpl

def get_assistant_service() -> AssistantService:
      return AssistantServiceImpl()