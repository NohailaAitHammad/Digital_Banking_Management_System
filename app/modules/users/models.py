from sqlalchemy import Integer, Enum, String
import enum
from typing import Optional
from app.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
# from app.modules.roles.models import Role
from sqlalchemy import ForeignKey
class StatusUser(enum.Enum):

      ACTIF = 'ACTIF'
      BLOQUE = 'BLOQUE'


class User(Base):

      __tablename__ = "users"

      id : Mapped[int] = mapped_column(Integer, primary_key=True)

      first_name : Mapped[str] = mapped_column(String, nullable=True)

      last_name : Mapped[str] = mapped_column(String, nullable=True)

      email : Mapped[str] = mapped_column(String, unique=True, nullable=False)

      password : Mapped[str] = mapped_column(String, nullable=False)

      status : Mapped[StatusUser] = mapped_column(
            Enum(
                  StatusUser,
                  name='status_user',
                  values_callable=lambda enum_cls : [
                              member.value for member in enum_cls
                  ]
            ),
            nullable=False
      )

      role_id : Mapped[Optional[int] ] = mapped_column(
            ForeignKey("roles.id"), 
            nullable=False)

      role : Mapped["Role"] = relationship(back_populates='users')

      client_assignments : Mapped[list["Assignment"]] = relationship(
            "Assignment",
            back_populates="client", foreign_keys="Assignment.client_id")

      gestionnaire_assignments: Mapped[list["Assignment"]] = relationship(
            "Assignment",
            back_populates="gestionnaire",
            foreign_keys="Assignment.gestionnaire_id")

      comptes: Mapped[list["Compte"]] = relationship(
            "Compte",
            back_populates="user"
            )
