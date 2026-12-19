import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
      Integer,
      String,
      Enum,
      Numeric,
      DateTime,
      ForeignKey,
      CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TypeTransaction(enum.Enum):
      DEPOT = "DEPOT"
      RETRAIT = "RETRAIT"
      VIREMENT = "VIREMENT"


class Transaction(Base):
      __tablename__ = "transactions"

      __table_args__ = (
            CheckConstraint("montant > 0", name="ck_transaction_montant_positif"),
      )

      id: Mapped[int] = mapped_column(Integer, primary_key=True)

      type: Mapped[TypeTransaction] = mapped_column(
            Enum(
                  TypeTransaction,
                  name="type_transaction",
                  values_callable=lambda enum_cls: [
                  member.value for member in enum_cls
                  ],
            ),
            nullable=False,
      )

      montant: Mapped[Decimal] = mapped_column(
            Numeric(15, 2),
            nullable=False,
      )

      date: Mapped[datetime] = mapped_column(
            DateTime(timezone=True),
            nullable=False,
      )

      motif: Mapped[str | None] = mapped_column(
            String(255),
            nullable=True,
      )

      depot: Mapped["Depot | None"] = relationship(
            "Depot",
            back_populates="transaction",
            uselist=False,
      )

      retrait: Mapped["Retrait | None"] = relationship(
            "Retrait",
            back_populates="transaction",
            uselist=False,
      )

      virement: Mapped["Virement | None"] = relationship(
            "Virement",
            back_populates="transaction",
            uselist=False,
      )


class Depot(Base):
      __tablename__ = "depots"

      id_transaction: Mapped[int] = mapped_column(
            ForeignKey("transactions.id"),
            primary_key=True,
      )

      id_compte: Mapped[int] = mapped_column(
            ForeignKey("comptes.id"),
            nullable=False,
      )

      transaction: Mapped["Transaction"] = relationship(
            "Transaction",
            back_populates="depot",
      )

      compte: Mapped["Compte"] = relationship(
            "Compte",
            back_populates="depots",
      )


class Retrait(Base):
      __tablename__ = "retraits"

      id_transaction: Mapped[int] = mapped_column(
            ForeignKey("transactions.id"),
            primary_key=True,
      )

      id_compte: Mapped[int] = mapped_column(
            ForeignKey("comptes.id"),
            nullable=False,
      )

      transaction: Mapped["Transaction"] = relationship(
            "Transaction",
            back_populates="retrait",
      )

      compte: Mapped["Compte"] = relationship(
            "Compte",
            back_populates="retraits",
      )


class Virement(Base):
      __tablename__ = "virements"

      id_transaction: Mapped[int] = mapped_column(
            ForeignKey("transactions.id"),
            primary_key=True,
      )

      id_compte_source: Mapped[int] = mapped_column(
            ForeignKey("comptes.id"),
            nullable=False,
      )

      id_compte_destination: Mapped[int] = mapped_column(
            ForeignKey("comptes.id"),
            nullable=False,
      )

      transaction: Mapped["Transaction"] = relationship(
            "Transaction",
            back_populates="virement",
      )

      compte_source: Mapped["Compte"] = relationship(
            "Compte",
            foreign_keys=[id_compte_source],
            back_populates="virements_sortants",
      )

      compte_destination: Mapped["Compte"] = relationship(
            "Compte",
            foreign_keys=[id_compte_destination],
            back_populates="virements_entrants",
      )