from fastapi import APIRouter, Depends, status

from app.auth.auth_dependencies import get_current_user, require_roles
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.roles.models import RoleName
from app.modules.users.schemas import UserResponse

from .dependencies import get_compte_service
from .schemas import CompteCreate, CompteResponse
from .service import CompteService

router = APIRouter(
      prefix="/comptes",
      tags=["Comptes"],
      dependencies=[Depends(get_current_user)],
)


@router.post(
      "/",
      response_model=CompteResponse,
      status_code=status.HTTP_201_CREATED,
      )
def create_compte(
      compte_data: CompteCreate,
      current_user: UserResponse = Depends(require_roles(RoleName.GESTIONNAIRE)),
      service: CompteService = Depends(get_compte_service),
) -> CompteResponse:
      return service.create_compte(compte_data, current_user)


@router.get("/", response_model=PaginatedResponse[CompteResponse])
def get_all_comptes(
      current_user: UserResponse = Depends(get_current_user),
      service: CompteService = Depends(get_compte_service),
      pagination: PaginationParams = Depends(),
) -> PaginatedResponse[CompteResponse]:
      return service.get_all_comptes(pagination, current_user)


@router.get("/numero/{numero_compte}", response_model=CompteResponse)
def get_compte_by_numero(
      numero_compte: str,
      current_user: UserResponse = Depends(get_current_user),
      service: CompteService = Depends(get_compte_service),
) -> CompteResponse:
      return service.get_compte_by_numero(numero_compte, current_user)


@router.get("/user/{user_id}", response_model=list[CompteResponse])
def get_comptes_by_user(
      user_id: int,
      current_user: UserResponse = Depends(get_current_user),
      service: CompteService = Depends(get_compte_service),
) -> list[CompteResponse]:
      return service.get_comptes_by_user(user_id, current_user)


@router.get("/{compte_id}", response_model=CompteResponse)
def get_compte_by_id(
      compte_id: int,
      current_user: UserResponse = Depends(get_current_user),
      service: CompteService = Depends(get_compte_service),
) -> CompteResponse:
      return service.get_compte_by_id(compte_id, current_user)


@router.patch("/{compte_id}/block", response_model=CompteResponse)
def block_compte(
      compte_id: int,
      current_user: UserResponse = Depends(require_roles(RoleName.GESTIONNAIRE)),
      service: CompteService = Depends(get_compte_service),
) -> CompteResponse:
      return service.block_compte(compte_id, current_user)


@router.patch("/{compte_id}/unblock", response_model=CompteResponse)
def unblock_compte(
      compte_id: int,
      current_user: UserResponse = Depends(require_roles(RoleName.GESTIONNAIRE)),
      service: CompteService = Depends(get_compte_service),
) -> CompteResponse:
      return service.unblock_compte(compte_id, current_user)
