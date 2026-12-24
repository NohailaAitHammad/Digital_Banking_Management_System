from abc import ABC, abstractmethod
from .schemas import AssistantRequest, AssistantResponse


class AssistantService(ABC):
      
      @abstractmethod
      def ask_question(self, question : AssistantRequest) -> AssistantResponse:
            pass

      @abstractmethod
      def get_answer_with_stream(self, client, model, conversation) -> str:
            pass

      