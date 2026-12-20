
import secrets

from .service import CompteService
from .repository import CompteRepository
from .mapper import CompteMapper
from .schemas import CompteCreate, CompteResponse
from .models import TypeCompte, StatutCompte

from .exceptions import (
      CompteNotFoundException,
      CompteAlreadyExistsException,
      CompteBlockedException
)

from app.modules.users.service import UserService
from app.modules.users.models import StatusUser
from app.modules.roles.models import RoleName
from app.modules.assignments.exceptions import RoleNotAuthorizedException, AssignmentNotFoundException, AssignmentAlreadyExistsException
from  app.modules.roles.exceptions import RoleNotFoundException
from  app.modules.users.exceptions import UserNotActiveException
from app.core.pagination import PaginationParams

class CompteServiceImpl(CompteService):

      def __init__(
            self,
            repository: CompteRepository,
            user_service: UserService
      ):
            self.repository = repository
            self.user_service = user_service

      def create_compte(
            self,
            compte_data: CompteCreate
      ) -> CompteResponse:

            user = self.user_service.get_by_id(compte_data.id_user)

            if user.role.name != RoleName.CLIENT:
                  raise RoleNotAuthorizedException()

            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            existing_compte = self.repository.get_by_user_and_type(
                  compte_data.id_user,
                  compte_data.type_compte
            )

            if existing_compte is not None:
                  raise CompteAlreadyExistsException()

            numero_compte = secrets.token_hex(8).upper()

            while self.repository.get_by_numero(numero_compte) is not None:
                  numero_compte = secrets.token_hex(8).upper()

            compte = CompteMapper.to_model(
                  compte_data,
                  numero_compte
            )

            self.repository.create(compte)
            self.repository.session.commit()

            return CompteMapper.to_response(compte)

      def get_compte_by_id(self, compte_id: int) -> CompteResponse:

            compte = self.repository.get_by_id(compte_id)

            if compte is None:
                  raise CompteNotFoundException(compte_id)

            return CompteMapper.to_response(compte)

      def get_compte_by_numero(
            self,
            numero_compte: str
      ) -> CompteResponse:

            compte = self.repository.get_by_numero(numero_compte)

            if compte is None:
                  raise CompteNotFoundException(None)

            return CompteMapper.to_response(compte)

      def get_comptes_by_user(
            self,
            user_id: int
      ) -> list[CompteResponse]:

            self.user_service.get_by_id(user_id)

            comptes = self.repository.get_by_user_id(user_id)

            return [
                  CompteMapper.to_response(compte)
                  for compte in comptes
            ]

      def get_all_comptes(self,  pagination : PaginationParams) -> list[CompteResponse]:

            comptes = self.repository.get_all(pagination)
            total = self.repository.count_all()

            items =  [
                  CompteMapper.to_response(compte)
                  for compte in comptes
            ]
            return {
                  "items" : items,
                  "total" : total,
                  "page" : pagination.page,
                  "size" : pagination.size,
                  "total_pages" : (total + pagination.size -1) // pagination.size
            }

      def block_compte(self, compte_id: int) -> CompteResponse:

            compte = self.repository.get_by_id(compte_id)

            if compte is None:
                  raise CompteNotFoundException()

            compte.statut = StatutCompte.BLOQUE

            self.repository.update(compte)
            self.repository.session.commit()

            return CompteMapper.to_response(compte)

      def unblock_compte(self, compte_id: int) -> CompteResponse:

            compte = self.repository.get_by_id(compte_id)

            if compte is None:
                  raise CompteNotFoundException(compte_id)

            compte.statut = StatutCompte.ACTIF

            self.repository.update(compte)
            self.repository.session.commit()

            return CompteMapper.to_response(compte)
