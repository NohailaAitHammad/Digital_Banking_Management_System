from fastapi import APIRouter, Depends, status, Query
from.service import UserService
from .dependencies import get_user_service
from .schemas import UserResponse, UserCreate, UserUpdate, UserLogin
from app.core.pagination import PaginationParams
from app.auth.auth_handler import sign_jwt
from app.core.security import verifiy_password
from app.modules.users.exceptions import UnauthourizedUser
from app.auth.auth_dependencies import get_current_user, require_roles

router = APIRouter(
      prefix="/users",
      tags=['Users'],
      dependencies=[Depends(get_current_user)]
)

@router.get("/search", status_code=200, response_model=list[UserResponse])
def search_users(
      query : str = Query(..., min_length=2),
      service : UserService = Depends(get_user_service)):
      return service.search_users(query)


@router.get("/{user_id}", status_code=200)

def get_user_by_id(
            user_id : int ,
            user :UserResponse =Depends(require_roles(['CLIENT', "GESTIONNAIRE", "ADMIN"])),
            service : UserService = Depends(get_user_service)):
      
      if user.id != user_id:
            raise UnauthourizedUser()
      
      return service.get_by_id(user_id)

@router.get("/email/{email}", status_code=200)
def get_user_by_email(
      email : str,
      user : UserResponse =Depends(require_roles(['CLIENT', "GESTIONNAIRE", "ADMIN"])),
      service : UserService = Depends(get_user_service)):

      if user.email != email:
            raise UnauthourizedUser()
      
      return service.get_user_by_email(email)

@router.get("/", status_code=200, dependencies=[Depends(require_roles(['ADMIN']))])
def get_all_users(
      service:UserService = Depends(get_user_service),
      pagination : PaginationParams = Depends()):
      
      return service.get_all_users(pagination)


@router.put('/{user_id}', status_code=200)
def update_user(
      user_id : int,
      update_data: UserUpdate,
      user : UserResponse =  Depends(require_roles(['GESTIONNAIRE', "CLIENT"])),
      service: UserService = Depends(get_user_service)):
      if user.id != user_id:
            raise UnauthourizedUser()
      
      return service.update_user(user_id, update_data)

@router.get('/block/{user_id}', status_code=200)
def block_user(
      user_id,
      user : UserResponse =  Depends(require_roles(['GESTIONNAIRE'])),
      service : UserService = Depends(get_user_service)):

      if user.id != user_id:
            raise UnauthourizedUser()
      
      return service.block_user(user_id)

@router.get('/unblock/{user_id}', status_code=200)
def unblock_user(
      user_id,
      user : UserResponse =  Depends(require_roles(['GESTIONNAIRE'])),
      service : UserService = Depends(get_user_service)):

      if user.id != user_id:
            raise UnauthourizedUser()
      
      return service.unblock_user(user_id)





