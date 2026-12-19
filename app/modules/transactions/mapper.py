from datetime import datetime, timezone
from decimal import Decimal

from .models import (
      Transaction,
      TypeTransaction,
      Depot,
      Retrait,
      Virement,
)


class TransactionMapper:

      @staticmethod
      def to_model(
            montant: Decimal,
            type_transaction: TypeTransaction,
            motif: str | None = None,
      ) -> Transaction:

            return Transaction(
                  type=type_transaction,
                  montant=montant,
                  date=datetime.now(timezone.utc),
                  motif=motif,
            )

      @staticmethod
      def to_depot(
            transaction: Transaction,
            id_compte: int,
      ) -> Depot:

            return Depot(
                  transaction=transaction,
                  id_compte=id_compte,
            )

      @staticmethod
      def to_retrait(
            transaction: Transaction,
            id_compte: int,
      ) -> Retrait:

            return Retrait(
                  transaction=transaction,
                  id_compte=id_compte,
            )

      @staticmethod
      def to_virement(
            transaction: Transaction,
            id_compte_source: int,
            id_compte_destination: int,
      ) -> Virement:

            return Virement(
                  transaction=transaction,
                  id_compte_source=id_compte_source,
                  id_compte_destination=id_compte_destination,
            )

      @staticmethod
      def to_response(transaction: Transaction):
            from .schemas import TransactionResponse

            return TransactionResponse.model_validate(transaction)