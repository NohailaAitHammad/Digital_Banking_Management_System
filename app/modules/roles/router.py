#Exposer les opérations à travers les endpoints FastAPI.
from fastapi import APIRouter, Depends, status
from .service import RoleService
from .dependencies import get_role_service
from .schemas import RoleCreate, RoleResponse
from app.core.pagination import PaginationParams

router = APIRouter(
      prefix="/roles",
      tags=['Roles']
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_route(
      role_data : RoleCreate,
      service : RoleService = Depends(get_role_service)
):
      return service.create_role(role_data)

@router.get("/", status_code=status.HTTP_200_OK)

def get_roles(
      service : RoleService = Depends(get_role_service), pagination : PaginationParams = Depends()):

      return service.get_all_roles(pagination)

@router.get("/{role_id}", response_model=RoleResponse, status_code=status.HTTP_200_OK)

def get_role_by_id(role_id : int, service : RoleService = Depends(get_role_service)):

      return service.get_by_id(role_id)

@router.get("/name/{name}", response_model=RoleResponse, status_code=status.HTTP_200_OK)

def get_role_by_name(name : str, service : RoleService = Depends(get_role_service)):

      return service.get_role_by_name(name)