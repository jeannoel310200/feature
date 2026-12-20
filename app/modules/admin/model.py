from datetime import datetime

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.shared.model.base import UUIDStampz


class Movie(Base, UUIDStampz):

    __tablename__ = "movies"

    title: Mapped[str | None] = mapped_column(String(255))

    video: Mapped[str | None] = mapped_column(String(2047))

    seance1_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    seance1_is_finished : Mapped[bool] = mapped_column(
        Boolean,nullable=False,default=False
    )

    seance2_at: Mapped[datetime | None] = mapped_column(
            DateTime(timezone=True), nullable=True
        )
    seance2_is_finished : Mapped[bool] = mapped_column(
        Boolean,nullable=False,default=False
    )

    
    