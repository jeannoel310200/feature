from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.modules.users.model import User

settings = get_settings()

async def create_admin(db:AsyncSession) -> User:
    admin = User(
        first_name="Admin",
        last_name="Admin app",
        email=settings.admin_email,
        hashed_password=settings.admin_password,
        role="admin"
    )

    db.add(admin)
    await db.commit()
    await db.refresh(admin)