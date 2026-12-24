import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.shared.model.base import UUIDStampz


class Profile(Base, UUIDStampz):
    __tablename__ = "profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )

    profile_full_name : Mapped[str] = mapped_column(String(50))

    profile_first_name: Mapped[str | None] = mapped_column(String(20))

    profile_last_name: Mapped[str | None] = mapped_column(String(20))

    profile_picture: Mapped[str | None] = mapped_column(String(512))

    updated_first_name_date: Mapped[datetime | None] = mapped_column(
            DateTime(timezone=True), nullable=True
        )

    updated_last_name_date: Mapped[datetime | None] = mapped_column(
            DateTime(timezone=True), nullable=True
        )
    
    updated_full_name_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    updated_picture_profile_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    user: Mapped["User"] = relationship("User", back_populates="profile")
