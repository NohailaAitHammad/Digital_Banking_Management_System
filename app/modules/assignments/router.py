from fastapi import APIRouter, Depends, status

from app.auth.auth_dependencies import get_current_user, require_roles
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.roles.models import RoleName
from app.modules.users.schemas import UserResponse

from .dependencies import get_assignment_service
from .schemas import AssignmentCreate, AssignmentResponse
from .service import AssignmentService

router = APIRouter(
      prefix="/assignments",
      tags=["Assignments"],
      dependencies=[Depends(get_current_user)],
)


@router.get("/", status_code=200, response_model=PaginatedResponse[AssignmentResponse])
def get_all_assignments(
      current_user: UserResponse = Depends(get_current_user),
      service: AssignmentService = Depends(get_assignment_service),
      pagination: PaginationParams = Depends(),
) -> PaginatedResponse[AssignmentResponse]:
      return service.get_all_assignments(pagination, current_user)


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=AssignmentResponse)
def create_assignment(
      data: AssignmentCreate,
      current_user: UserResponse = Depends(require_roles(RoleName.ADMIN)),
      service: AssignmentService = Depends(get_assignment_service),
) -> AssignmentResponse:
      return service.create_assignment(data, current_user)


@router.get("/client/{client_id}", status_code=200, response_model=list[AssignmentResponse])
def get_by_client_id(
      client_id: int,
      current_user: UserResponse = Depends(get_current_user),
      service: AssignmentService = Depends(get_assignment_service),
) -> list[AssignmentResponse]:
      return service.get_assignment_by_client(client_id, current_user)


@router.get(
      "/gestionnaire/{gestionnaire_id}",
      status_code=200,
      response_model=list[AssignmentResponse],
)
def get_by_gestionnaire_id(
      gestionnaire_id: int,
      current_user: UserResponse = Depends(get_current_user),
      service: AssignmentService = Depends(get_assignment_service),
) -> list[AssignmentResponse]:
      return service.get_assignment_by_gestionnaire(gestionnaire_id, current_user)


@router.patch(
      "/reassign/{client_id}/{new_gestionnaire_id}",
      status_code=200,
      response_model=AssignmentResponse,
)
@router.get(
      "/reassign/{client_id}/{new_gestionnaire_id}",
      status_code=200,
      response_model=AssignmentResponse,
)
def reassign_client(
      client_id: int,
      new_gestionnaire_id: int,
      current_user: UserResponse = Depends(require_roles(RoleName.ADMIN)),
      service: AssignmentService = Depends(get_assignment_service),
) -> AssignmentResponse:
      return service.reassign_client(client_id, new_gestionnaire_id, current_user)


@router.get("/{assignment_id}", status_code=200, response_model=AssignmentResponse)
def get_assignment_by_id(
      assignment_id: int,
      current_user: UserResponse = Depends(get_current_user),
      service: AssignmentService = Depends(get_assignment_service),
) -> AssignmentResponse:
      return service.get_assignment_by_id(assignment_id, current_user)
