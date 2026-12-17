from fastapi import APIRouter, Depends, status
from.service import UserService
from .dependencies import get_user_service
from .schemas import UserResponse, UserCreate, UserUpdate

router = APIRouter(
      prefix="/users",
      tags=['Users']
)

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(user_data : UserCreate, role_name: str = "CLIENT", service : UserService = Depends(get_user_service)):
      return service.create_user(user_data, role_name)

@router.get("/{user_id}", status_code=200)
def get_user_by_id(user_id : int, service : UserService = Depends(get_user_service)):
      return service.get_by_id(user_id)

@router.get("/email/{email}", status_code=200)
def get_user_by_email(email : str, service : UserService = Depends(get_user_service)):
      return service.get_user_by_email(email)

@router.get("/", status_code=200)
def get_all_users(service:UserService = Depends(get_user_service)):
      return service.get_all_users()


@router.put('/{user_id}', status_code=200)
def update_user(user_id : int, update_data: UserUpdate, service: UserService = Depends(get_user_service)):
      return service.update_user(user_id, update_data)

@router.get('/block/{user_id}', status_code=200)
def block_user(user_id, service : UserService = Depends(get_user_service)):
      return service.block_user(user_id)

@router.get('/unblock/{user_id}', status_code=200)
def unblock_user(user_id, service : UserService = Depends(get_user_service)):
      return service.unblock_user(user_id)

