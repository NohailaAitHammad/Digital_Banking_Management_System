"""Implémentation des opérations financières.

RBAC + IDOR : seul un CLIENT peut opérer, et uniquement sur ses
propres comptes. Les règles métier existantes sont conservées :
compte actif, solde suffisant, plafonds par opération et journalier,
virement entre comptes du même client, atomicité (commit/rollback).
"""

from datetime import datetime, time, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from app.auth.auht_exception import InsufficientRoleException
from app.core.exceptions import AppException
from app.core.logger import get_logger
from app.core.pagination import PaginatedResponse, PaginationParams
from app.modules.accounts.exceptions import (
      CompteBlockedException,
      CompteNotFoundException,
      CompteOwnerNotAuthorizedException,
)
from app.modules.accounts.models import Compte, StatutCompte, TypeCompte
from app.modules.accounts.repository import CompteRepository
from app.modules.roles.models import RoleName
from app.modules.users.exceptions import UserNotActiveException
from app.modules.users.models import StatusUser
from app.modules.users.schemas import UserResponse
from app.modules.users.service import UserService

from .exceptions import (
      ComptesIdentiquesException,
      MontantInvalideException,
      PlafondJournalierDepasseException,
      PlafondOperationDepasseException,
      SoldeInsuffisantException,
      VirementEntreClientsDifferentsException,
)
from .mapper import TransactionMapper
from .models import TypeTransaction
from .repository import TransactionRepository
from .schemas import (
      DepotCreate,
      RetraitCreate,
      TransactionResponse,
      VirementCreate,
)
from .service import TransactionService

logger = get_logger(__name__)


class TransactionServiceImpl(TransactionService):
      def __init__(
            self,
            repository: TransactionRepository,
            compte_repository: CompteRepository,
            user_service: UserService,
      ):
            self.repository = repository
            self.compte_repository = compte_repository
            self.user_service = user_service

      # Méthodes communes
      @staticmethod
      def _require_client(current_user: UserResponse) -> None:
            if current_user.role.name != RoleName.CLIENT:
                  raise InsufficientRoleException()

      @staticmethod
      def _check_ownership(compte: Compte, current_user: UserResponse) -> None:
            if compte.id_user != current_user.id:
                  raise CompteOwnerNotAuthorizedException()

      @staticmethod
      def _validate_montant(montant: Decimal) -> None:
            if not montant.is_finite() or montant <= Decimal("0"):
                  raise MontantInvalideException()

      def _get_compte_for_update(self, compte_id: int) -> Compte:
            compte = self.compte_repository.get_by_id_for_update(compte_id)
            if compte is None:
                  raise CompteNotFoundException(compte_id)
            return compte

      def _validate_compte(self, compte: Compte) -> None:
            if compte.statut != StatutCompte.ACTIF:
                  raise CompteBlockedException()

            user = self.user_service.get_by_id(compte.id_user)
            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

      @staticmethod
      def _get_daily_period() -> tuple[datetime, datetime]:
            timezone_maroc = ZoneInfo("Africa/Casablanca")
            now = datetime.now(timezone_maroc)
            date_debut = datetime.combine(
                  now.date(), time.min, tzinfo=timezone_maroc
            )
            date_fin = datetime.combine(
                  now.date(), time.max, tzinfo=timezone_maroc
            )
            return (
                  date_debut.astimezone(timezone.utc),
                  date_fin.astimezone(timezone.utc),
            )

      @staticmethod
      def _get_limites(
            type_compte: TypeCompte,
      ) -> tuple[Decimal, Decimal]:
            if type_compte == TypeCompte.COURANT:
                  return Decimal("2000.00"), Decimal("5000.00")
            if type_compte == TypeCompte.EPARGNE:
                  return Decimal("500.00"), Decimal("1000.00")
            raise ValueError("Type de compte inconnu.")

      def _rollback_and_raise(self, operation: str, error: Exception):
            self.repository.session.rollback()
            if isinstance(error, AppException):
                  logger.warning("%s refusée : %s", operation, error.message)
            else:
                  logger.exception("Failed %s", operation)
            raise error

      # Dépôt
      def effectuer_depot(
            self, depot_data: DepotCreate, current_user: UserResponse
      ) -> TransactionResponse:
            try:
                  self._require_client(current_user)
                  self._validate_montant(depot_data.montant)

                  compte = self._get_compte_for_update(depot_data.id_compte)
                  self._check_ownership(compte, current_user)
                  self._validate_compte(compte)

                  compte.solde += depot_data.montant

                  transaction = TransactionMapper.to_model(
                  montant=depot_data.montant,
                  type_transaction=TypeTransaction.DEPOT,
                  motif=depot_data.motif,
                  )
                  self.repository.create(transaction)
                  self.repository.create_depot(
                  TransactionMapper.to_depot(transaction, compte.id)
                  )
                  self.repository.session.commit()
                  return TransactionMapper.to_response(transaction)
            except Exception as error:
                  self._rollback_and_raise("depot", error)

      # Retrait
      def effectuer_retrait(
            self, retrait_data: RetraitCreate, current_user: UserResponse
      ) -> TransactionResponse:
            try:
                  self._require_client(current_user)
                  self._validate_montant(retrait_data.montant)

                  compte = self._get_compte_for_update(retrait_data.id_compte)
                  self._check_ownership(compte, current_user)
                  self._validate_compte(compte)

                  if compte.solde < retrait_data.montant:
                        raise SoldeInsuffisantException()

                  plafond_operation, plafond_journalier = self._get_limites(
                  compte.type_compte
                  )
                  if retrait_data.montant > plafond_operation:
                        raise PlafondOperationDepasseException()

                  date_debut, date_fin = self._get_daily_period()
                  total_retraits = (
                  self.repository.get_total_retraits_by_compte_and_period(
                        compte.id, date_debut, date_fin
                  )
                  )
                  if total_retraits + retrait_data.montant > plafond_journalier:
                        raise PlafondJournalierDepasseException()

                  compte.solde -= retrait_data.montant

                  transaction = TransactionMapper.to_model(
                  montant=retrait_data.montant,
                  type_transaction=TypeTransaction.RETRAIT,
                  motif=retrait_data.motif,
                  )
                  self.repository.create(transaction)
                  self.repository.create_retrait(
                  TransactionMapper.to_retrait(transaction, compte.id)
                  )
                  self.repository.session.commit()
                  return TransactionMapper.to_response(transaction)
            except Exception as error:
                  self._rollback_and_raise("retrait", error)

      # Virement
      def effectuer_virement(
            self, virement_data: VirementCreate, current_user: UserResponse
      ) -> TransactionResponse:
            try:
                  self._require_client(current_user)
                  self._validate_montant(virement_data.montant)

                  if (
                  virement_data.id_compte_source
                  == virement_data.id_compte_destination
                  ):
                        raise ComptesIdentiquesException()

                  comptes = {}
                  for compte_id in sorted(
                  [
                        virement_data.id_compte_source,
                        virement_data.id_compte_destination,
                  ]
                  ):
                        comptes[compte_id] = self._get_compte_for_update(compte_id)

                  compte_source = comptes[virement_data.id_compte_source]
                  compte_destination = comptes[virement_data.id_compte_destination]

                  self._check_ownership(compte_source, current_user)
                  self._validate_compte(compte_source)
                  self._validate_compte(compte_destination)

                  if compte_source.id_user != compte_destination.id_user:
                        raise VirementEntreClientsDifferentsException()

                  if compte_source.solde < virement_data.montant:
                        raise SoldeInsuffisantException()

                  compte_source.solde -= virement_data.montant
                  compte_destination.solde += virement_data.montant

                  transaction = TransactionMapper.to_model(
                  montant=virement_data.montant,
                  type_transaction=TypeTransaction.VIREMENT,
                  motif=virement_data.motif,
                  )
                  self.repository.create(transaction)
                  self.repository.create_virement(
                  TransactionMapper.to_virement(
                        transaction,
                        compte_source.id,
                        compte_destination.id,
                  )
                  )
                  self.repository.session.commit()
                  return TransactionMapper.to_response(transaction)
            except Exception as error:
                  self._rollback_and_raise("virement", error)

      # Historique
      def get_history_by_compte(
            self,
            id_compte: int,
            pagination: PaginationParams,
            current_user: UserResponse,
      ) -> PaginatedResponse[TransactionResponse]:
            compte = self.compte_repository.get_by_id(id_compte)
            if compte is None:
                  raise CompteNotFoundException(id_compte)

            if (
                  current_user.role.name == RoleName.CLIENT
                  and compte.id_user != current_user.id
            ):
                  raise CompteOwnerNotAuthorizedException()

            transactions = self.repository.get_history_by_compte(
                  id_compte, pagination
            )
            total = self.repository.count_history_by_compte(id_compte)
            items = [
                  TransactionMapper.to_response(transaction)
                  for transaction in transactions
            ]
            return PaginatedResponse.build(items, total, pagination)
