import logging

logger = logging.getLogger(__name__)

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import hash_password
from app.modules.users.model import User
from app.modules.users.repository import UserRepository

settings = get_settings()

async def create_admin(db:AsyncSession) -> User:
    user_repo = UserRepository(db)
    exist_admin = await user_repo.get_by_email(str(settings.admin_email))
    if exist_admin:
        return None
    admin = User(
        first_name="Admin",
        last_name="Admin app",
        email=settings.admin_email,
        hashed_password=hash_password(settings.admin_password),
        role="admin"
    )

    db.add(admin)
    await db.commit()
    logger.info("Bootstrap admin user and profile created: %s", admin.email)