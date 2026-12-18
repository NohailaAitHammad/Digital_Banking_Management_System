from sqlalchemy import Integer, String, DateTime
from app.core.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey

class Assignment(Base):
      __tablename__ = "assignments"

      id : Mapped[int] = mapped_column(Integer, primary_key=True)

      date_assignment : Mapped[DateTime] = mapped_column(DateTime, nullable=False)

      date_fin: Mapped[DateTime | None] = mapped_column(
            DateTime(timezone=True),
            nullable=True
            )

      client_id : Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

      gestionnaire_id : Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)

      client : Mapped["User"] = relationship("User",back_populates="client_assignments", foreign_keys=[client_id])

      gestionnaire : Mapped[list["User"]] = relationship("User",back_populates="gestionnaire_assignments", foreign_keys=[gestionnaire_id])