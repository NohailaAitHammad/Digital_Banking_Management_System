from abc import abstractmethod

from app.core.pagination import PaginatedResponse, PaginationParams
from app.core.service.base_service import BaseService
from app.modules.users.schemas import UserResponse

from .models import Assignment
from .schemas import AssignmentCreate, AssignmentResponse


class AssignmentService(BaseService[Assignment]):
      @abstractmethod
      def create_assignment(
            self, data: AssignmentCreate, current_user: UserResponse
      ) -> AssignmentResponse:
            pass

      @abstractmethod
      def get_assignment_by_id(
            self, assignment_id: int, current_user: UserResponse
      ) -> AssignmentResponse:
            pass

      @abstractmethod
      def get_assignment_by_client(
            self, client_id: int, current_user: UserResponse
      ) -> list[AssignmentResponse]:
            pass

      @abstractmethod
      def get_assignment_by_gestionnaire(
            self, gestionnaire_id: int, current_user: UserResponse
      ) -> list[AssignmentResponse]:
            pass

      @abstractmethod
      def get_all_assignments(
            self, pagination: PaginationParams, current_user: UserResponse
      ) -> PaginatedResponse[AssignmentResponse]:
            pass

      @abstractmethod
      def reassign_client(
            self,
            client_id: int,
            new_gestionnaire_id: int,
            current_user: UserResponse,
      ) -> AssignmentResponse:
            pass
