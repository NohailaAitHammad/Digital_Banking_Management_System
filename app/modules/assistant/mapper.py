from .schemas import AssistantResponse

class AssistantMapper:

      @staticmethod
      def to_answer(answer):
            return AssistantResponse(answer=answer)
