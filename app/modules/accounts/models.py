
import enum

from sqlalchemy import (
      Integer,
      String,
      Enum,
      Numeric,
      DateTime,
      ForeignKey
)
from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TypeCompte(enum.Enum):
      COURANT = "COURANT"
      EPARGNE = "EPARGNE"


class StatutCompte(enum.Enum):
      ACTIF = "ACTIF"
      BLOQUE = "BLOQUE"


class Compte(Base):

      __tablename__ = "comptes"

      id: Mapped[int] = mapped_column(
            Integer,
            primary_key=True
      )

      numero_compte: Mapped[str] = mapped_column(
            String(30),
            unique=True,
            nullable=False
      )

      solde: Mapped[Decimal] = mapped_column(
            Numeric(15, 2),
            nullable=False,
            default=Decimal("0.00")
      )

      type_compte: Mapped[TypeCompte] = mapped_column(
            Enum(
                  TypeCompte,
                  name="type_compte",
                  values_callable=lambda enum_cls: [
                  member.value for member in enum_cls
                  ]
            ),
            nullable=False
      )

      statut: Mapped[StatutCompte] = mapped_column(
            Enum(
                  StatutCompte,
                  name="statut_compte",
                  values_callable=lambda enum_cls: [
                  member.value for member in enum_cls
                  ]
            ),
            nullable=False,
            default=StatutCompte.ACTIF
      )

      date_ouverture: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            nullable=False
      )

      id_user: Mapped[int] = mapped_column(
            ForeignKey("users.id"),
            nullable=False
      )

      user: Mapped["User"] = relationship(
            "User",
            back_populates="comptes"
      )

      depots: Mapped[list["Depot"]] = relationship(
      "Depot",
      back_populates="compte",
      )

      retraits: Mapped[list["Retrait"]] = relationship(
      "Retrait",
      back_populates="compte",
      )

      virements_sortants: Mapped[list["Virement"]] = relationship(
      "Virement",
      foreign_keys="Virement.id_compte_source",
      back_populates="compte_source",
      )

      virements_entrants: Mapped[list["Virement"]] = relationship(
      "Virement",
      foreign_keys="Virement.id_compte_destination",
      back_populates="compte_destination",
      )
