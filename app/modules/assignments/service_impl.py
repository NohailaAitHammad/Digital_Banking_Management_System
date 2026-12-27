from datetime import datetime, timezone

from app.auth.auht_exception import InsufficientRoleException
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.roles.models import RoleName
from app.modules.users.exceptions import UserNotActiveException
from app.modules.users.models import StatusUser
from app.modules.users.schemas import UserResponse
from app.modules.users.service import UserService

from .exceptions import (
      AssignmentAlreadyExistsException,
      AssignmentNotFoundException,
      RoleNotAuthorizedException,
)
from .mapper import AssignmentMapper
from .models import Assignment
from .repository import AssignmentRepository
from .schemas import AssignmentCreate, AssignmentResponse
from .service import AssignmentService


class AssignmentServiceImpl(AssignmentService):
      def __init__(
            self, repository: AssignmentRepository, user_service: UserService
      ):
            self.repository = repository
            self.user_service = user_service

      # Contrôles 
      @staticmethod
      def _require_admin(current_user: UserResponse) -> None:
            if current_user.role.name != RoleName.ADMIN:
                  raise InsufficientRoleException()

      @staticmethod
      def _check_visible(
            assignment: Assignment, current_user: UserResponse
      ) -> None:
            if current_user.role.name == RoleName.ADMIN:
                  return
            if current_user.id in (
                  assignment.client_id,
                  assignment.gestionnaire_id,
            ):
                  return
            raise InsufficientRoleException()

      def _validate_client_and_gestionnaire(
            self, client_id: int, gestionnaire_id: int
      ) -> None:
            client = self.user_service.get_by_id(client_id)
            gestionnaire = self.user_service.get_by_id(gestionnaire_id)

            if client.role.name != RoleName.CLIENT:
                  raise RoleNotAuthorizedException()
            if gestionnaire.role.name != RoleName.GESTIONNAIRE:
                  raise RoleNotAuthorizedException()
            if client.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            if gestionnaire.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

      #  Création / réaffectation (ADMIN) 
      def create_assignment(
            self, data: AssignmentCreate, current_user: UserResponse
      ) -> AssignmentResponse:
            self._require_admin(current_user)
            self._validate_client_and_gestionnaire(
                  data.client_id, data.gestionnaire_id
            )

            if self.repository.get_active__by_client_id(data.client_id):
                  raise AssignmentAlreadyExistsException()

            new_assignment = AssignmentMapper.to_model(data)
            self.repository.create(new_assignment)
            self.repository.session.commit()
            self.repository.session.refresh(new_assignment)
            # Recharge avec client/gestionnaire + rôles pour la réponse.
            return AssignmentMapper.to_response(
                  self.repository.get_by_id(new_assignment.id)
            )

      def reassign_client(
            self,
            client_id: int,
            new_gestionnaire_id: int,
            current_user: UserResponse,
      ) -> AssignmentResponse:
            self._require_admin(current_user)
            self._validate_client_and_gestionnaire(
                  client_id, new_gestionnaire_id
            )

            current_assignment = self.repository.get_active_by_client_id(client_id)
            if current_assignment is None:
                  raise AssignmentNotFoundException(None)

            if current_assignment.gestionnaire_id == new_gestionnaire_id:
                  raise AssignmentAlreadyExistsException()

            current_assignment.date_fin = datetime.now(timezone.utc)

            new_assignment = AssignmentMapper.to_model(
                  AssignmentCreate(
                  client_id=client_id,
                  gestionnaire_id=new_gestionnaire_id,
                  )
            )
            self.repository.create(new_assignment)
            self.repository.session.commit()
            self.repository.session.refresh(new_assignment)
            return AssignmentMapper.to_response(
                  self.repository.get_by_id(new_assignment.id)
            )

      #  Lecture
      def get_by_id(
            self,
            assignment_id: int,
            current_user: UserResponse | None = None,
      ) -> AssignmentResponse:
            assignment = self.repository.get_by_id(assignment_id)
            if assignment is None:
                  raise AssignmentNotFoundException(assignment_id)
            if current_user is not None:
                  self._check_visible(assignment, current_user)
            return AssignmentMapper.to_response(assignment)

      def get_assignment_by_id(
            self, assignment_id: int, current_user: UserResponse
      ) -> AssignmentResponse:
            return self.get_by_id(assignment_id, current_user)

      def get_assignment_by_client(
            self, client_id: int, current_user: UserResponse
      ) -> list[AssignmentResponse]:
            assignments = self.repository.get_by_client_id(client_id)
            visible = []
            for assignment in assignments:
                  try:
                        self._check_visible(assignment, current_user)
                  except InsufficientRoleException:
                        continue
                  visible.append(AssignmentMapper.to_response(assignment))

            if assignments and not visible:
                  raise InsufficientRoleException()
            if (
                  not assignments
                  and current_user.role.name == RoleName.CLIENT
                  and current_user.id != client_id
            ):
                  raise InsufficientRoleException()
            return visible

      def get_assignment_by_gestionnaire(
            self, gestionnaire_id: int, current_user: UserResponse
      ) -> list[AssignmentResponse]:
            if (
                  current_user.role.name != RoleName.ADMIN
                  and current_user.id != gestionnaire_id
            ):
                  raise InsufficientRoleException()

            assignments = self.repository.get_by_gestionnaire_id(gestionnaire_id)
            return [
                  AssignmentMapper.to_response(assignment)
                  for assignment in assignments
            ]

      def get_all_assignments(
            self, pagination: PaginationParams, current_user: UserResponse
      ) -> PaginatedResponse[AssignmentResponse]:
            if current_user.role.name == RoleName.ADMIN:
                  assignments = self.repository.get_all(pagination)
                  total = self.repository.count_all()
            elif current_user.role.name == RoleName.GESTIONNAIRE:
                  assignments = self.repository.get_page_filtered(
                  pagination, gestionnaire_id=current_user.id
                  )
                  total = self.repository.count_filtered(
                  gestionnaire_id=current_user.id
                  )
            else:  # CLIENT
                  assignments = self.repository.get_page_filtered(
                  pagination, client_id=current_user.id
                  )
                  total = self.repository.count_filtered(client_id=current_user.id)

            items = [
                  AssignmentMapper.to_response(assignment)
                  for assignment in assignments
            ]
            return PaginatedResponse.build(items, total, pagination)