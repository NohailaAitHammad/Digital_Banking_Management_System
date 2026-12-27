from fastapi import APIRouter, Depends, status

from app.auth.auth_dependencies import get_current_user, require_roles
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.roles.models import RoleName
from app.modules.users.schemas import UserResponse

from .dependencies import get_transaction_service
from .schemas import (
      DepotCreate,
      RetraitCreate,
      TransactionResponse,
      VirementCreate,
)
from .service import TransactionService

router = APIRouter(
      prefix="/transactions",
      tags=["Transactions"],
      dependencies=[Depends(get_current_user)],
)


@router.post(
      "/depot",
      response_model=TransactionResponse,
      status_code=status.HTTP_201_CREATED,
)
def effectuer_depot(
      depot_data: DepotCreate,
      current_user: UserResponse = Depends(require_roles(RoleName.CLIENT)),
      service: TransactionService = Depends(get_transaction_service),
) -> TransactionResponse:
      return service.effectuer_depot(depot_data, current_user)


@router.post(
      "/retrait",
      response_model=TransactionResponse,
      status_code=status.HTTP_201_CREATED,
)
def effectuer_retrait(
      retrait_data: RetraitCreate,
      current_user: UserResponse = Depends(require_roles(RoleName.CLIENT)),
      service: TransactionService = Depends(get_transaction_service),
) -> TransactionResponse:
      return service.effectuer_retrait(retrait_data, current_user)


@router.post(
      "/virement",
      response_model=TransactionResponse,
      status_code=status.HTTP_201_CREATED,
)
def effectuer_virement(
      virement_data: VirementCreate,
      current_user: UserResponse = Depends(require_roles(RoleName.CLIENT)),
      service: TransactionService = Depends(get_transaction_service),
) -> TransactionResponse:
      return service.effectuer_virement(virement_data, current_user)


@router.get(
      "/compte/{id_compte}/historique",
      response_model=PaginatedResponse[TransactionResponse],
)
def get_history_by_compte(
      id_compte: int,
      current_user: UserResponse = Depends(get_current_user),
      service: TransactionService = Depends(get_transaction_service),
      pagination: PaginationParams = Depends(),
) -> PaginatedResponse[TransactionResponse]:
      return service.get_history_by_compte(id_compte, pagination, current_user)
