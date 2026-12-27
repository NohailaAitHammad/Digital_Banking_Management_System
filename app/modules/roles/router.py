from fastapi import APIRouter, Depends, status

from app.auth.auth_dependencies import require_roles
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.roles.models import RoleName

from .dependencies import get_role_service
from .schemas import RoleCreate, RoleResponse
from .service import RoleService

router = APIRouter(
      prefix="/roles",
      tags=['Roles'],
      dependencies=[Depends(require_roles(RoleName.ADMIN))],
)

@router.get(
      "/",
      status_code=status.HTTP_200_OK,
      response_model=PaginatedResponse[RoleResponse],
)
def get_roles(
      service: RoleService = Depends(get_role_service),
      pagination: PaginationParams = Depends(),
) -> PaginatedResponse[RoleResponse]:
      return service.get_all_roles(pagination)

@router.get(
      "/{role_id}",
      response_model=RoleResponse,
      status_code=status.HTTP_200_OK,
)
def get_role_by_id(
      role_id: int,
      service: RoleService = Depends(get_role_service),
      ) -> RoleResponse:
      return service.get_by_id(role_id)


@router.get(
      "/name/{name}",
      response_model=RoleResponse,
      status_code=status.HTTP_200_OK,
)
def get_role_by_name(
      name: RoleName,
      service: RoleService = Depends(get_role_service),
) -> RoleResponse:
      return service.get_role_by_name(name)
