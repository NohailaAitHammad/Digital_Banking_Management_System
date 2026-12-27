import secrets

from app.auth.auht_exception import InsufficientRoleException
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.assignments.exceptions import RoleNotAuthorizedException
from app.modules.roles.models import RoleName
from app.modules.users.exceptions import UserNotActiveException
from app.modules.users.models import StatusUser
from app.modules.users.schemas import UserResponse
from app.modules.users.service import UserService

from .exceptions import (
      CompteAlreadyExistsException,
      CompteNotFoundException,
      CompteOwnerNotAuthorizedException,
)
from .mapper import CompteMapper
from .models import Compte, StatutCompte
from .repository import CompteRepository
from .schemas import CompteCreate, CompteResponse
from .service import CompteService

_STAFF = (RoleName.ADMIN, RoleName.GESTIONNAIRE)


class CompteServiceImpl(CompteService):
      def __init__(
            self,
            repository: CompteRepository,
            user_service: UserService,
      ):
            self.repository = repository
            self.user_service = user_service

      #  Contrôles d'autorisation 
      @staticmethod
      def _require_gestionnaire(current_user: UserResponse) -> None:
            if current_user.role.name != RoleName.GESTIONNAIRE:
                  raise InsufficientRoleException()

      @staticmethod
      def _check_ownership(compte: Compte, current_user: UserResponse) -> None:
            if (
                  current_user.role.name == RoleName.CLIENT
                  and compte.id_user != current_user.id
            ):
                  raise CompteOwnerNotAuthorizedException()

      #  Création 
      def create_compte(
            self, compte_data: CompteCreate, current_user: UserResponse
      ) -> CompteResponse:
            self._require_gestionnaire(current_user)

            user = self.user_service.get_by_id(compte_data.id_user)

            if user.role.name != RoleName.CLIENT:
                  raise RoleNotAuthorizedException()

            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

            existing_compte = self.repository.get_by_user_and_type(
                  compte_data.id_user,
                  compte_data.type_compte,
            )
            if existing_compte is not None:
                  raise CompteAlreadyExistsException()

            numero_compte = secrets.token_hex(8).upper()
            while self.repository.get_by_numero(numero_compte) is not None:
                  numero_compte = secrets.token_hex(8).upper()

            compte = CompteMapper.to_model(compte_data, numero_compte)
            self.repository.create(compte)
            self.repository.session.commit()
            self.repository.session.refresh(compte)
            return CompteMapper.to_response(compte)

      #  Lecture
      def get_compte_by_id(
            self, compte_id: int, current_user: UserResponse
      ) -> CompteResponse:
            compte = self.repository.get_by_id(compte_id)
            if compte is None:
                  raise CompteNotFoundException(compte_id)
            self._check_ownership(compte, current_user)
            return CompteMapper.to_response(compte)

      def get_compte_by_numero(
            self, numero_compte: str, current_user: UserResponse
      ) -> CompteResponse:
            compte = self.repository.get_by_numero(numero_compte)
            if compte is None:
                  raise CompteNotFoundException()
            self._check_ownership(compte, current_user)
            return CompteMapper.to_response(compte)

      def get_comptes_by_user(
            self, user_id: int, current_user: UserResponse
      ) -> list[CompteResponse]:
            if (
                  current_user.role.name == RoleName.CLIENT
                  and current_user.id != user_id
            ):
                  raise CompteOwnerNotAuthorizedException()

            self.user_service.get_by_id(user_id)
            comptes = self.repository.get_by_user_id(user_id)
            return [CompteMapper.to_response(compte) for compte in comptes]

      def get_all_comptes(
            self, pagination: PaginationParams, current_user: UserResponse
      ) -> PaginatedResponse[CompteResponse]:
            if current_user.role.name == RoleName.CLIENT:
                  comptes = self.repository.get_page_by_user_id(
                  current_user.id, pagination
                  )
                  total = self.repository.count_by_user_id(current_user.id)
            else:
                  comptes = self.repository.get_all(pagination)
                  total = self.repository.count_all()

            items = [CompteMapper.to_response(compte) for compte in comptes]
            return PaginatedResponse.build(items, total, pagination)

      #  Blocage / déblocage
      def block_compte(
            self, compte_id: int, current_user: UserResponse
      ) -> CompteResponse:
            return self._set_statut(compte_id, StatutCompte.BLOQUE, current_user)

      def unblock_compte(
            self, compte_id: int, current_user: UserResponse
      ) -> CompteResponse:
            return self._set_statut(compte_id, StatutCompte.ACTIF, current_user)

      def _set_statut(
            self,
            compte_id: int,
            statut: StatutCompte,
            current_user: UserResponse,
      ) -> CompteResponse:
            self._require_gestionnaire(current_user)

            compte = self.repository.get_by_id(compte_id)
            if compte is None:
                  raise CompteNotFoundException(compte_id)

            compte.statut = statut
            self.repository.update(compte)
            self.repository.session.commit()
            self.repository.session.refresh(compte)
            return CompteMapper.to_response(compte)
