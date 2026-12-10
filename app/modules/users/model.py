from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import String

from app.db.base import Base
from app.shared.model.base import UUIDStampz

class User(Base,UUIDStampz):

    __tablename__ = "user"

    first_name : Mapped[str] = mapped_column(
        String(20),nullable=False,index=True
    )
    last_name : Mapped[str] = mapped_column(
        String(20),nullable=False,index=True
    )
    email : Mapped[str] = mapped_column(
        String(150),nullable=False,unique=True,index=True
    )
    hash_password : Mapped[str] = mapped_column(
        String(2047),nullable=False
    )
