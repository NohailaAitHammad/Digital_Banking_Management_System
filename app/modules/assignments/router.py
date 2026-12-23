from fastapi import APIRouter, Depends, status
from .service import AssignmentService
from .dependencies import  get_assignment_service
from .schemas import AssignmentCreate, AssignmentResponse, AssignmentUpdate
from app.core.pagination import PaginationParams
from app.auth.auth_dependencies import get_current_user


router = APIRouter(
      prefix="/assignments",
      tags=["Assignments"],
      dependencies=[Depends(get_current_user)]
)

@router.get("/", status_code=200)
def get_all_assignments(service : AssignmentService = Depends(get_assignment_service),  pagination : PaginationParams = Depends()):
      return service.get_all_assignments(pagination)

@router.post("/",status_code=201)
def create_assignment(data : AssignmentCreate, service : AssignmentService = Depends(get_assignment_service)):
      return service.create_assignment(data)

@router.get("/{assignment_id}", status_code=200)
def get_by_assignment_id(assignment_id : int, service : AssignmentService = Depends(get_assignment_service)):
      return service.get_by_id(assignment_id)

@router.get("/client/{client_id}", status_code=200)
def get_by_client_id(client_id : int, service : AssignmentService = Depends(get_assignment_service)):
      return service.get_assignment_by_client(client_id)

@router.get("/gestionnaire/{gestionnaire_id}", status_code=200)
def get_by_getstionnaire_id(gestionnaire_id : int, service : AssignmentService = Depends(get_assignment_service)):
      return service.get_assignment_by_gestionnaire(gestionnaire_id)

@router.get("/reassign/{client_id}/{new_gestionnaire_id}", status_code=200)
def reassign_client(client_id : int, new_gestionnaire_id : int,service : AssignmentService = Depends(get_assignment_service) ):
      return service.reassign_client(client_id, new_gestionnaire_id)