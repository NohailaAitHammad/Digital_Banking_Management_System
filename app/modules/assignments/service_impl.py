from .service import AssignmentService
from .schemas import AssignmentCreate, AssignmentUpdate, AssignmentResponse
from .models import Assignment
from .mapper import AssignmentMapper
from .repository import AssignmentRepository
from app.modules.users.service import UserService
from app.modules.roles.models import RoleName
from app.modules.users.models import StatusUser

from .exceptions import AssignmentAlreadyExistsException, AssignmentNotFoundException, RoleNotAuthorizedException
from app.modules.users.exceptions import UserNotActiveException
from datetime import datetime, timezone
from app.core.pagination import PaginationParams

class AssignmentServiceImpl(AssignmentService):
      def __init__(self, repository : AssignmentRepository, user_service : UserService):
            self.repository = repository
            self.user_service = user_service

      def create_assignment(self, data : AssignmentCreate):

            client = self.user_service.get_by_id(data.client_id)

            gestionnaire = self.user_service.get_by_id(data.gestionnaire_id)

            if client.role.name != RoleName.CLIENT:
                  raise RoleNotAuthorizedException()

            if gestionnaire.role.name != RoleName.GESTIONNAIRE:
                  raise RoleNotAuthorizedException()

            if client.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            
            if gestionnaire.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            
            assignment = self.repository.get_active__by_client_id(data.client_id)

            if assignment:
                  raise AssignmentAlreadyExistsException()
            
            new_assignment = AssignmentMapper.to_model(data)

            self.repository.create(new_assignment)

            self.repository.session.commit()

            return AssignmentMapper.to_response(new_assignment)


      def get_by_id(self, assignment_id : int)-> AssignmentResponse:

            assignment = self.repository.get_by_id(assignment_id)

            if assignment is None:
                  raise AssignmentNotFoundException(assignment_id)
            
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

      def get_all_assignments(self,  pagination : PaginationParams) -> list[AssignmentResponse]:

            assignments = self.repository.get_all(pagination)
            total = self.repository.count_all()

            items =  [
                  AssignmentMapper.to_response(assig)
                  for assig in assignments]

            return {
                  "items" : items,
                  "total" : total,
                  "page" : pagination.page,
                  "size" : pagination.size,
                  "total_pages" : (total + pagination.size -1) // pagination.size
            }

            

      def reassign_client(self, client_id: int, new_gestionnaire_id : int) -> AssignmentResponse:

            client = self.user_service.get_by_id(client_id)

            if client.role.name != RoleName.CLIENT:
                  raise RoleNotAuthorizedException()

            if client.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            curent_affectaction = self.repository.get_active__by_client_id(client_id)

            if curent_affectaction is None:
                  raise AssignmentNotFoundException(None)
            
            new_gestionnaire =  self.user_service.get_by_id(new_gestionnaire_id)

            if new_gestionnaire.role.name != RoleName.GESTIONNAIRE:
                  raise RoleNotAuthorizedException()

            if new_gestionnaire.status != StatusUser.ACTIF:
                  raise UserNotActiveException()
            if curent_affectaction.gestionnaire_id == new_gestionnaire_id:
                  raise AssignmentAlreadyExistsException()

            curent_affectaction.date_fin = datetime.now(timezone.utc)

            new_assignemnt_data = AssignmentCreate(client_id=client_id, gestionnaire_id=new_gestionnaire_id, date_assignment=datetime.now())

            new_assignemnt = AssignmentMapper.to_model(new_assignemnt_data)

            self.repository.create(new_assignemnt)

            self.repository.session.commit()

            return AssignmentMapper.to_response(new_assignemnt)

