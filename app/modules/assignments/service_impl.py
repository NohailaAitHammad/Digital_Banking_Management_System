from .service import AssignmentService
from .schemas import AssignmentCreate, AssignmentUpdate, AssignmentResponse
from .models import Assignment
from .mapper import AssignmentMapper
from .repository import AssignmentRepository
from app.modules.users.service import UserService
from app.modules.roles.models import RoleName
from app.modules.users.models import StatusUser

from .exceptions import RoleNotAutorized, UserNotActiveException, AssignmentAreadyExist,AssignmentNotFound

from datetime import datetime, timezone

class AssignmentServiceImpl(AssignmentService):
      def __init__(self, repository : AssignmentRepository, user_service : UserService):
            self.repository = repository
            self.user_service = user_service

      def create_assignment(self, data : AssignmentCreate):

            client = self.user_service.get_by_id(data.client_id)

            gestionnaire = self.user_service.get_by_id(data.gestionnaire_id)

            if client.role.name != RoleName.CLIENT:
                  raise RoleNotAutorized()

            if gestionnaire.role.name != RoleName.GESTIONNAIRE:
                  raise RoleNotAutorized()

            if client.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            
            if gestionnaire.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            
            assignment = self.repository.get_active__by_client_id(data.client_id)

            if assignment:
                  raise AssignmentAreadyExist()
            
            new_assignment = AssignmentMapper.to_model(data)

            self.repository.create(new_assignment)

            self.repository.session.commit()

            return AssignmentMapper.to_response(new_assignment)


      def get_by_id(self, assignment_id : int)-> AssignmentResponse:

            assignment = self.repository.get_by_id(assignment_id)

            if assignment is None:
                  raise AssignmentNotFound()
            
            return AssignmentMapper.to_response(assignment)

      def get_assignment_by_client(self, client_id: int) -> list[AssignmentResponse]:

            assignemnts = self.repository.get_by_client_id(client_id)

            return [
                  AssignmentMapper.to_response(assig)
                  for assig in assignemnts
            ]
      

      def get_assignment_by_gestionnaire(self, gestionnaire_id: int) -> list[AssignmentResponse]:

            assignemnts = self.repository.get_by_gestionnaire_id(gestionnaire_id)

            return [
                  AssignmentMapper.to_response(assig)
                  for assig in assignemnts
            ]

      def get_all_assignments(self) -> list[AssignmentResponse]:

            assignments = self.repository.get_all()
            return [
                  AssignmentMapper.to_response(assig)
                  for assig in assignments]
      

      def reassign_client(self, client_id: int, new_gestionnaire_id : int) -> AssignmentResponse:

            client = self.user_service.get_by_id(client_id)

            if client.role.name != RoleName.CLIENT:
                  raise RoleNotAutorized()

            if client.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            curent_affectaction = self.repository.get_active__by_client_id(client_id)

            if curent_affectaction is None:
                  raise AssignmentNotFound()
            
            new_gestionnaire =  self.user_service.get_by_id(new_gestionnaire_id)

            if new_gestionnaire.role.name != RoleName.GESTIONNAIRE:
                  raise RoleNotAutorized()

            if new_gestionnaire.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            if curent_affectaction.gestionnaire_id == new_gestionnaire_id:
                  raise AssignmentAreadyExist()

            curent_affectaction.date_fin = datetime.now(timezone.utc)

            new_assignemnt_data = AssignmentCreate(client_id=client_id, gestionnaire_id=new_gestionnaire_id, date_assignment=datetime.now())

            new_assignemnt = AssignmentMapper.to_model(new_assignemnt_data)

            self.repository.create(new_assignemnt)

            self.repository.session.commit()

            return AssignmentMapper.to_response(new_assignemnt)

