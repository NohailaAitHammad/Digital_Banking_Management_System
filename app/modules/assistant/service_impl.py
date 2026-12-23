from .service import AssistantService
from openai import OpenAI
from app.core.config import settings
from .prompt import BANKING_SYSTEM_PROMPT
from .mapper import AssistantMapper
from .exceptions import AssistantResponseException
from .schemas import AssistantRequest, AssistantResponse
class AssistantServiceImpl(AssistantService):

      def ask_question(self, question : AssistantRequest) -> AssistantResponse:
            conversation = self.create_conversation(system_text=BANKING_SYSTEM_PROMPT,user_text=question.question)

            client = self.get_openrouter_client(api_key=settings.openroute_api_key, base_url=settings.openroute_base_url)

            response = self.get_answer(client=client ,model=settings.openroute_model, conversation=conversation)

            return AssistantMapper.to_answer(answer=response)

      def create_conversation(self, system_text, user_text):

            return [
                        {
                        "role" : "system",
                        "content" : system_text
                        },
                        {
                        "role" : "user",
                        "content" : user_text
                        }
                  ]


      def get_openrouter_client(self, api_key,base_url) -> OpenAI:

            client = OpenAI(
                  api_key=api_key,
                  base_url=base_url
            )
            return client

      def get_answer(self, client, model, conversation) -> str:

            response =  client.chat.completions.create(
                  model=model,
                  messages=conversation,
                  temperature=settings.temperature,
                  top_p=settings.top_p,
                  max_tokens=settings.max_token
            )

            answer =  response.choices[0].message.content

            if not answer or not answer.strip():
                  raise AssistantResponseException()

            return answer