from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import String,Boolean

from app.db.base import Base
from app.shared.model.base import UUIDStampz

class RegisterPending(Base,UUIDStampz):

    __tablename__ = "register"

    register_first_name : Mapped[str] = mapped_column(
        String(20),nullable=False,index=True
    )
    register_last_name : Mapped[str] = mapped_column(
        String(20),nullable=False,index=True
    )
    register_email : Mapped[str] = mapped_column(
        String(150),nullable=False,unique=True,index=True
    )
    register_password : Mapped[str] = mapped_column(
        String(2047),nullable=False
    )
    register_code : Mapped[str|None] = mapped_column(
        String(10),unique=True
    )
    register_token : Mapped[str|None] = mapped_column(
        String(2047),unique=True,nullable=True,index=True
    )
    register_role : Mapped[str] = mapped_column(
        String(10),nullable=False,default="user"
    )
    is_sent_email : Mapped[bool] = mapped_column(
        Boolean,nullable=False,default=False
    )
    is_verified_after_register : Mapped[bool] = mapped_column(
        Boolean,nullable=False,default=False
    )
