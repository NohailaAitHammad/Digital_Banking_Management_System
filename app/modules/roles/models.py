from sqlalchemy import Integer, Enum
import enum
from app.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.modules.users.models import User

class RoleName(enum.Enum):
      ADMIN = 'ADMIN'
      GESTIONNAIRE = 'GESTIONNAIRE'
      CLIENT = 'CLIENT'


class Role(Base):
      #table dans la base de données
      __tablename__ = "roles"

      id : Mapped[int] = mapped_column(Integer, primary_key=True)

      name : Mapped[RoleName] = mapped_column(
            Enum(
                  RoleName,
                  name="role_name",
                  values_callable=lambda enum_cls : [
                        member.value for member in enum_cls
                  ]
            ),
            nullable=False,
            unique=True
      )

      users: Mapped[list[User]] = relationship(
            back_populates="user"
      )
