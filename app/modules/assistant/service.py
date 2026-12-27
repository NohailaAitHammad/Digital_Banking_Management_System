
from abc import ABC, abstractmethod

from .schemas import AssistantRequest, AssistantResponse

class AssistantService(ABC):
      @abstractmethod
      def ask_question_without_stream(
            self, question: AssistantRequest
      ) -> AssistantResponse:
            pass

      @abstractmethod
      def ask_question_with_stream(
            self, question: AssistantRequest
      ) -> AssistantResponse:
            pass

