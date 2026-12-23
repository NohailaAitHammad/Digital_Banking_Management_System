from abc import ABC, abstractmethod
from .schemas import AssistantRequest, AssistantResponse


class AssistantService(ABC):
      
      @abstractmethod
      def ask_question(self, question : AssistantRequest) -> AssistantResponse:
            pass