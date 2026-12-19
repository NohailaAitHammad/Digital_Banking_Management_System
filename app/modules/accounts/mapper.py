
from datetime import datetime, timezone
from decimal import Decimal

from .models import Compte, StatutCompte
from .schemas import CompteCreate, CompteResponse


class CompteMapper:

      @staticmethod
      def to_model(
            compte_data: CompteCreate,
            numero_compte: str
      ) -> Compte:

            return Compte(
                  numero_compte=numero_compte,
                  solde=Decimal("0.00"),
                  type_compte=compte_data.type_compte,
                  statut=StatutCompte.ACTIF,
                  date_ouverture=datetime.now(timezone.utc),
                  id_user=compte_data.id_user
            )

      @staticmethod
      def to_response(compte: Compte) -> CompteResponse:
            return CompteResponse.model_validate(compte)
