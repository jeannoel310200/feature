from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    pass

from app.modules.register.model import RegisterPending
from app.modules.users.model import User