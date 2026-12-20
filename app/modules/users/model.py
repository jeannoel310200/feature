import enum
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import String,Enum

from app.db.base import Base
from app.shared.model.base import UUIDStampz

class UserRole(str, enum.Enum):
    admin = "admin"
    user = "user"

class User(Base,UUIDStampz):

    __tablename__ = "users"

    first_name : Mapped[str] = mapped_column(
        String(20),nullable=False,index=True
    )
    last_name : Mapped[str] = mapped_column(
        String(20),nullable=False,index=True
    )
    email : Mapped[str] = mapped_column(
        String(150),nullable=False,unique=True,index=True
    )
    hashed_password : Mapped[str] = mapped_column(
        String(2047),nullable=False
    )
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole), nullable=False, default=UserRole.user
    )
