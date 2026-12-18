from fastapi import APIRouter, Depends, status

from .dependencies import get_transaction_service
from .service import TransactionService
from .schemas import (
      DepotCreate,
      RetraitCreate,
      VirementCreate,
      TransactionResponse,
)


router = APIRouter(
      prefix="/transactions",
      tags=["Transactions"],
)


@router.post(
      "/depot",
      response_model=TransactionResponse,
      status_code=status.HTTP_201_CREATED,
)
def effectuer_depot(
      depot_data: DepotCreate,
      service: TransactionService = Depends(get_transaction_service),
):
      return service.effectuer_depot(depot_data)


@router.post(
      "/retrait",
      response_model=TransactionResponse,
      status_code=status.HTTP_201_CREATED,
)
def effectuer_retrait(
      retrait_data: RetraitCreate,
      service: TransactionService = Depends(get_transaction_service),
):
      return service.effectuer_retrait(retrait_data)


@router.post(
      "/virement",
      response_model=TransactionResponse,
      status_code=status.HTTP_201_CREATED,
)
def effectuer_virement(
      virement_data: VirementCreate,
      service: TransactionService = Depends(get_transaction_service),
):
      return service.effectuer_virement(virement_data)


@router.get(
      "/compte/{id_compte}/historique",
      response_model=list[TransactionResponse],
)
def get_history_by_compte(
      id_compte: int,
      service: TransactionService = Depends(get_transaction_service),
):
      return service.get_history_by_compte(id_compte)