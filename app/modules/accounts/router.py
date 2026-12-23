
from fastapi import APIRouter, Depends, status

from .schemas import CompteCreate, CompteResponse
from .dependencies import get_compte_service
from .service import CompteService
from app.core.pagination import PaginationParams
from app.auth.auth_dependencies import get_current_user

router = APIRouter(
      prefix="/comptes",
      tags=["Comptes"],
      dependencies=[Depends(get_current_user)]
)

@router.post(
      "/",
      response_model=CompteResponse,
      status_code=status.HTTP_201_CREATED
)

def create_compte(
      compte_data: CompteCreate,
      service: CompteService = Depends(get_compte_service)
):
      return service.create_compte(compte_data)


@router.get(
      "/",
      response_model=list[CompteResponse]
)
def get_all_comptes(
      service: CompteService = Depends(get_compte_service),  pagination : PaginationParams = Depends()
):
      return service.get_all_comptes(pagination)


@router.get(
      "/numero/{numero_compte}",
      response_model=CompteResponse
)
def get_compte_by_numero(
      numero_compte: str,
      service: CompteService = Depends(get_compte_service)
):
      return service.get_compte_by_numero(numero_compte)


@router.get(
      "/user/{user_id}",
      response_model=list[CompteResponse]
)
def get_comptes_by_user(
      user_id: int,
      service: CompteService = Depends(get_compte_service)
):
      return service.get_comptes_by_user(user_id)


@router.get(
      "/{compte_id}",
      response_model=CompteResponse
)
def get_compte_by_id(
      compte_id: int,
      service: CompteService = Depends(get_compte_service)
):
      return service.get_compte_by_id(compte_id)


@router.patch(
      "/{compte_id}/block",
      response_model=CompteResponse
)
def block_compte(
      compte_id: int,
      service: CompteService = Depends(get_compte_service)
):
      return service.block_compte(compte_id)


@router.patch(
      "/{compte_id}/unblock",
      response_model=CompteResponse
)
def unblock_compte(
      compte_id: int,
      service: CompteService = Depends(get_compte_service)
):
      return service.unblock_compte(compte_id)
