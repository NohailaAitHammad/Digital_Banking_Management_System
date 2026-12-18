
from pydantic import BaseModel, ConfigDict
from datetime import datetime
from decimal import Decimal

from .models import TypeCompte, StatutCompte


class CompteBase(BaseModel):
      type_compte: TypeCompte


class CompteCreate(CompteBase):
      id_user: int


class CompteResponse(BaseModel):
      id: int
      numero_compte: str
      solde: Decimal
      type_compte: TypeCompte
      statut: StatutCompte
      date_ouverture: datetime
      id_user: int

      model_config = ConfigDict(from_attributes=True)
