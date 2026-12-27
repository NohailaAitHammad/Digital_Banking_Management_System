import re

from openai import (
      OpenAI,
      APIConnectionError,
      APITimeoutError,
      APIStatusError,
      OpenAIError
)

from app.core.config import settings

from .service import AssistantService
from .prompt import BANKING_SYSTEM_PROMPT
from .mapper import AssistantMapper
from .exceptions import (
      AssistantInvalidQuestionException,
      AssistantProviderException,
      AssistantProviderTimeoutException,
      AssistantResponseException
)
from .schemas import AssistantRequest, AssistantResponse


class AssistantServiceImpl(AssistantService):

      MAX_QUESTION_LENGTH = 2000
      MAX_RESPONSE_LENGTH = 8000

      def ask_question_with_stream(self, question: AssistantRequest) -> AssistantResponse:

            validated_question = self.validate_question(
                  question=question.question
            )

            conversation = self.create_conversation(
                  system_text=BANKING_SYSTEM_PROMPT,
                  user_text=validated_question
            )

            client = self.get_openrouter_client(
                  api_key=settings.OPENROUTER_API_KEY,
                  base_url=settings.OPENROUTER_BASE_URL
            )

            response = self.get_answer_with_stream(
                  client=client,
                  model=settings.OPENROUTER_MODEL,
                  conversation=conversation
            )

            validated_response = self.validate_response(
                  response=response
            )

            return AssistantMapper.to_answer(answer=validated_response)

      def ask_question_without_stream(self, question : AssistantRequest):
            validated_question = self.validate_question(
                              question=question.question
                        )
            
            conversation = self.create_conversation(
                  system_text=BANKING_SYSTEM_PROMPT,
                  user_text=validated_question
            )

            client = self.get_openrouter_client(
                  api_key=settings.OPENROUTER_API_KEY,
                  base_url=settings.OPENROUTER_BASE_URL
            )

            response = self.get_answer(
                  client=client,
                  model=settings.OPENROUTER_MODEL,
                  conversation=conversation
            )

            validated_response = self.validate_response(
                  response=response
            )

            return AssistantMapper.to_answer(answer=validated_response)

      def validate_question(self, question: str) -> str:

            if not isinstance(question, str):
                  raise AssistantInvalidQuestionException()

            question = question.strip()

            if not question:
                  raise AssistantInvalidQuestionException()

            if len(question) > self.MAX_QUESTION_LENGTH:
                  raise AssistantInvalidQuestionException()

            return question

      def create_conversation(self, system_text, user_text):

            return [
                  {
                  "role": "system",
                  "content": system_text
                  },
                  {
                  "role": "user",
                  "content": user_text
                  }
            ]

      def get_openrouter_client(self, api_key, base_url) -> OpenAI:
            if not api_key:
                  raise AssistantProviderException()

            return OpenAI(
                  api_key=api_key,
                  base_url=base_url,
                  timeout=30.0
            )

      def get_answer(self, client, model, conversation) -> str:

            try:
                  response = client.chat.completions.create(
                  model=model,
                  messages=conversation,
                  temperature=settings.LLM_TEMPERATURE,
                  top_p=settings.LLM_TOP_P,
                  max_tokens=settings.LLM_MAX_TOKENS,
                  )

                  if not response.choices:
                        raise AssistantResponseException()

                  answer = response.choices[0].message.content

                  if not isinstance(answer, str) or not answer.strip():
                        raise AssistantResponseException()

                  return answer.strip()

            except APITimeoutError as error:
                  raise AssistantProviderTimeoutException() from error

            except (APIConnectionError, APIStatusError) as error:
                  raise AssistantProviderException() from error

            except OpenAIError as error:
                  raise AssistantProviderException() from error

      def validate_response(self, response: str) -> str:

            if not isinstance(response, str):
                  raise AssistantResponseException()

            response = response.strip()

            if not response:
                  raise AssistantResponseException()

            if len(response) > self.MAX_RESPONSE_LENGTH:
                  raise AssistantResponseException()

            return response

      def get_answer_with_stream(self, client, model, conversation) -> str:
            try:
                  stream = client.chat.completions.create(
                        model=model,
                        messages=conversation,
                        temperature=settings.LLM_TEMPERATURE,
                        top_p=settings.LLM_TOP_P,
                        max_tokens=settings.LLM_MAX_TOKENS,
                        stream=True
                  )

                  answer = ""

                  for chunk in stream:
                        if not chunk.choices:
                              continue

                        content = chunk.choices[0].delta.content

                        if content:
                              answer += content

                  return answer.strip()

            except APITimeoutError as error:
                  raise AssistantProviderTimeoutException() from error

            except (APIConnectionError, APIStatusError) as error:
                  raise AssistantProviderException() from error

            except OpenAIError as error:
                  raise AssistantProviderException() from error

