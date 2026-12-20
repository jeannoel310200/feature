from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_token
from app.db.session import get_db
from app.modules.users.model import UserRole
from app.modules.users.repository import UserRepository

from app.core.config import get_settings

settings=get_settings()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.app_prefix}/auth/login")
# Variante sans erreur automatique pour les routes publiques qui veulent
# seulement savoir, si possible, qui les appelle.
optional_oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.app_prefix}/auth/login", auto_error=False)
#oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/docs/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    payload = decode_token(token)
    if not payload or "userId" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = await UserRepository(db).get_by_id(payload["userId"])
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


async def get_optional_current_user(
    token: str | None = Depends(optional_oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    """Utilisateur connecté s'il envoie un jeton valide, sinon None. Un jeton
    absent, expiré ou invalide n'empêche pas l'accès à une route publique."""
    if not token:
        return None
    payload = decode_token(token)
    if not payload or "userId" not in payload:
        return None
    return await UserRepository(db).get_by_id(payload["userId"])


def require_role(*roles: UserRole):
    allowed = {r.value for r in roles}

    async def _check(user=Depends(get_current_user)):
        user_role = user.role.value if isinstance(user.role, UserRole) else str(user.role)
        if user_role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return _check


def require_admin(user=Depends(get_current_user)):
    user_role = user.role.value if isinstance(user.role, UserRole) else str(user.role)
    if user_role != UserRole.admin.value:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return user