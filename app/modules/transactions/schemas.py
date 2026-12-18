from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from .models import TypeTransaction


class TransactionBase(BaseModel):
      montant: Decimal = Field(gt=0, max_digits=15, decimal_places=2)
      motif: str | None = Field(default=None, max_length=255)


class DepotCreate(TransactionBase):
      id_compte: int


class RetraitCreate(TransactionBase):
      id_compte: int


class VirementCreate(TransactionBase):
      id_compte_source: int
      id_compte_destination: int


class TransactionResponse(BaseModel):
      id: int
      type: TypeTransaction
      montant: Decimal
      date: datetime
      motif: str | None

      model_config = ConfigDict(from_attributes=True)


class DepotResponse(BaseModel):
      id_transaction: int
      id_compte: int
      transaction: TransactionResponse

      model_config = ConfigDict(from_attributes=True)


class RetraitResponse(BaseModel):
      id_transaction: int
      id_compte: int
      transaction: TransactionResponse

      model_config = ConfigDict(from_attributes=True)


class VirementResponse(BaseModel):
      id_transaction: int
      id_compte_source: int
      id_compte_destination: int
      transaction: TransactionResponse

      model_config = ConfigDict(from_attributes=True)