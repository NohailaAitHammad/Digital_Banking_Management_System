from .schemas import AssignmentResponse, AssignmentUpdate, AssignmentCreate
from abc import ABC, abstractmethod
from app.core.service.base_service import BaseService
from app.models import User, Assignment
from app.core.pagination import PaginationParams
class AssignmentService(BaseService[Assignment]):

      @abstractmethod
      def create_assignment(self, data : AssignmentCreate):
            pass

      @abstractmethod
      def get_by_id(self, assignment_id : int):
            pass

      @abstractmethod
      def get_assignment_by_client(self, client_id: int):
            pass

      @abstractmethod
      def get_assignment_by_gestionnaire(self, gestionnaire_id: int):
            pass

      @abstractmethod
      def get_all_assignments(self, pagination : PaginationParams):
            pass

      @abstractmethod
      def reassign_client(self, client_id: int, new_gestionnaire_id : int):
            pass
