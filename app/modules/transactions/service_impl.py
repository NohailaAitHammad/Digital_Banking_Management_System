from datetime import datetime, time, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

from app.modules.accounts.models import (
      Compte,
      TypeCompte,
      StatutCompte,
)
from app.modules.accounts.repository import CompteRepository
from app.modules.users.service import UserService
from app.modules.users.models import StatusUser

from .service import TransactionService
from .repository import TransactionRepository
from .mapper import TransactionMapper
from .models import TypeTransaction
from .schemas import (
      DepotCreate,
      RetraitCreate,
      VirementCreate,
      TransactionResponse,
)
from .exceptions import (
      MontantInvalideException,
      SoldeInsuffisantException,
      PlafondOperationDepasseException,
      PlafondJournalierDepasseException,
      ComptesIdentiquesException,
      VirementEntreClientsDifferentsException,
      TransactionNotFoundException
)

from app.modules.users.exceptions import (UserNotActiveException)
from app.modules.accounts.exceptions import (CompteNotFoundException, CompteBlockedException)
from app.core.pagination import PaginationParams
from app.core.logger import get_logger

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


      def _validate_montant(self, montant: Decimal) -> None:

            if not montant.is_finite() or montant <= Decimal("0"):
                  raise MontantInvalideException()

      def _get_compte_for_update(self, compte_id: int) -> Compte:

            compte = self.compte_repository.get_by_id_for_update(compte_id)

            if compte is None:
                  raise CompteNotFoundException()

            return compte

      def _validate_compte(self, compte: Compte) -> None:

            if compte.statut != StatutCompte.ACTIF:
                  raise CompteBlockedException()

            user = self.user_service.get_by_id(compte.id_user)

            if user.status != StatusUser.ACTIF:
                  raise UserNotActiveException()

      def _get_daily_period(self):

            timezone_maroc = ZoneInfo("Africa/Casablanca")

            now = datetime.now(timezone_maroc)

            date_debut = datetime.combine(
                  now.date(),
                  time.min,
                  tzinfo=timezone_maroc,
            )

            date_fin = datetime.combine(
                  now.date(),
                  time.max,
                  tzinfo=timezone_maroc,
            )

            return date_debut.astimezone(timezone.utc), date_fin.astimezone(timezone.utc)

      def _get_limites(self, type_compte: TypeCompte):

            if type_compte == TypeCompte.COURANT:
                  return Decimal("2000.00"), Decimal("5000.00")

            if type_compte == TypeCompte.EPARGNE:
                  return Decimal("500.00"), Decimal("1000.00")

            raise ValueError("Type de compte inconnu.")


      # Partie C : Dépôt


      def effectuer_depot(
            self,
            depot_data: DepotCreate,
      ) -> TransactionResponse:

            try:
                  logger.info("Starting deposit operation")

                  self._validate_montant(depot_data.montant)

                  compte = self._get_compte_for_update(
                  depot_data.id_compte
                  )

                  self._validate_compte(compte)

                  compte.solde += depot_data.montant

                  transaction = TransactionMapper.to_model(
                  montant=depot_data.montant,
                  type_transaction=TypeTransaction.DEPOT,
                  motif=depot_data.motif,
                  )

                  self.repository.create(transaction)

                  depot = TransactionMapper.to_depot(
                  transaction,
                  compte.id,
                  )

                  self.repository.create_depot(depot)

                  self.repository.session.commit()

                  logger.info("Deposit completed successfully")

                  return TransactionMapper.to_response(transaction)

            except Exception:

                  logger.exception("Failed depot")

                  self.repository.session.rollback()
                  raise


      # Partie D : Retrait


      def effectuer_retrait(
            self,
            retrait_data: RetraitCreate,
      ) -> TransactionResponse:

            try:
                  logger.info("Starting retrait operation")
                  self._validate_montant(retrait_data.montant)

                  compte = self._get_compte_for_update(
                  retrait_data.id_compte
                  )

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
                        compte.id,
                        date_debut,
                        date_fin,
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

                  retrait = TransactionMapper.to_retrait(
                  transaction,
                  compte.id,
                  )

                  self.repository.create_retrait(retrait)

                  self.repository.session.commit()
                  logger.info("Retrait completed successfully")

                  return TransactionMapper.to_response(transaction)

            except Exception:
                  logger.exception("Failed  retrait")
                  self.repository.session.rollback()
                  raise


      # Partie E : Virement


      def effectuer_virement(
            self,
            virement_data: VirementCreate,
      ) -> TransactionResponse:

            try:
                  logger.info("Starting virement operation")
                  self._validate_montant(virement_data.montant)

                  if (
                  virement_data.id_compte_source
                  == virement_data.id_compte_destination
                  ):
                        raise ComptesIdentiquesException()

                  ids_comptes = sorted([
                  virement_data.id_compte_source,
                  virement_data.id_compte_destination,
                  ])

                  comptes = {}

                  for compte_id in ids_comptes:
                        comptes[compte_id] = self._get_compte_for_update(
                        compte_id
                        )

                  compte_source = comptes[virement_data.id_compte_source]
                  compte_destination = comptes[virement_data.id_compte_destination]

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

                  virement = TransactionMapper.to_virement(
                  transaction,
                  compte_source.id,
                  compte_destination.id,
                  )

                  self.repository.create_virement(virement)

                  self.repository.session.commit()

                  logger.info("Virement completed successfully")

                  return TransactionMapper.to_response(transaction)

            except Exception:
                  
                  logger.exception("Failed virement")

                  self.repository.session.rollback()
                  raise

      # Partie F : Historique

      def get_history_by_compte(
            self,
            id_compte: int,
            pagination : PaginationParams
      ) -> list[TransactionResponse]:

            compte = self.compte_repository.get_by_id(id_compte)

            if compte is None:
                  raise CompteNotFoundException()

            transactions = self.repository.get_history_by_compte(
                  id_compte, pagination
            )
            total = self.repository.count_all()


            items =[
                  TransactionMapper.to_response(transaction)
                  for transaction in transactions
            ]
            return {
                  "items" : items,
                  "total" : total,
                  "page" : pagination.page,
                  "size" : pagination.size,
                  "total_pages" : (total + pagination.size -1) // pagination.size
            }