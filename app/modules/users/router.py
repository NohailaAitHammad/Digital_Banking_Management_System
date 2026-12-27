from fastapi import APIRouter, Depends, Query, status

from app.auth.auth_dependencies import get_current_user, require_roles
from app.auth.auht_exception import InsufficientRoleException
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.roles.models import RoleName

from .dependencies import get_user_service
from .schemas import UserResponse, UserUpdate
from .service import UserService

router = APIRouter(
      prefix="/users",
      tags=["Users"],
      dependencies=[Depends(get_current_user)],
)

_STAFF = (RoleName.ADMIN, RoleName.GESTIONNAIRE)


def _check_self_or_staff(current_user: UserResponse, user_id: int) -> None:
      if current_user.id != user_id and current_user.role.name not in _STAFF:
            raise InsufficientRoleException()


@router.get("/search", status_code=200, response_model=list[UserResponse])
def search_users(
      query: str = Query(..., min_length=2),
      current_user: UserResponse = Depends(require_roles(*_STAFF)),
      service: UserService = Depends(get_user_service),
) -> list[UserResponse]:
      return service.search_users(query)


@router.get(
      "/",
      status_code=200,
      response_model=PaginatedResponse[UserResponse],
      dependencies=[Depends(require_roles(RoleName.ADMIN))],
)
def get_all_users(
      service: UserService = Depends(get_user_service),
      pagination: PaginationParams = Depends(),
) -> PaginatedResponse[UserResponse]:
      return service.get_all_users(pagination)


@router.get("/{user_id}", status_code=200, response_model=UserResponse)
def get_user_by_id(
      user_id: int,
      current_user: UserResponse = Depends(get_current_user),
      service: UserService = Depends(get_user_service),
) -> UserResponse:
      _check_self_or_staff(current_user, user_id)
      return service.get_by_id(user_id)


@router.get("/email/{email}", status_code=200, response_model=UserResponse)
def get_user_by_email(
      email: str,
      current_user: UserResponse = Depends(get_current_user),
      service: UserService = Depends(get_user_service),
) -> UserResponse:
      if current_user.email != email and current_user.role.name not in _STAFF:
            raise InsufficientRoleException()
      return service.get_user_by_email(email)


@router.put("/{user_id}", status_code=200, response_model=UserResponse)
def update_user(
      user_id: int,
      update_data: UserUpdate,
      current_user: UserResponse = Depends(get_current_user),
      service: UserService = Depends(get_user_service),
) -> UserResponse:
      if current_user.id != user_id and current_user.role.name != RoleName.ADMIN:
            raise InsufficientRoleException()
      return service.update_user(user_id, update_data)


@router.patch("/block/{user_id}", status_code=200, response_model=UserResponse)
@router.get("/block/{user_id}", status_code=200, response_model=UserResponse)
def block_user(
      user_id: int,
      current_user: UserResponse = Depends(require_roles(*_STAFF)),
      service: UserService = Depends(get_user_service),
) -> UserResponse:
      if current_user.id == user_id:
            raise InsufficientRoleException()
      return service.block_user(user_id)


@router.patch("/unblock/{user_id}", status_code=200, response_model=UserResponse)
@router.get("/unblock/{user_id}", status_code=200, response_model=UserResponse)
def unblock_user(
      user_id: int,
      current_user: UserResponse = Depends(require_roles(*_STAFF)),
      service: UserService = Depends(get_user_service),
) -> UserResponse:
      return service.unblock_user(user_id)
