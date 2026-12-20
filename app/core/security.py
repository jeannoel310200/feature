import secrets
import jwt
from uuid import uuid4
from typing import Any
from jwt.exceptions import InvalidTokenError
from passlib.context import CryptContext
from datetime import timedelta,datetime,timezone

from app.core.config import get_settings

settings = get_settings()

pwd_context = CryptContext(schemes=["pbkdf2_sha256"],deprecated="auto")

def _generate_code() -> str:
  return f"{secrets.randbelow(1_000_000):06d}"

def hash_password(password:str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password:str,hashed_password:str) -> bool:
    return pwd_context.verify(plain_password,hashed_password)


def create_access_token(user_id:str,email:str,role:str,expire_delta: timedelta|None=None) -> str:
    now = datetime.now(timezone.utc)
    exp = now + (expire_delta or timedelta(minutes=settings.expire_access_token))
    payload : dict[str,str] = {
      "userId":user_id,
      "role":role,
      "sub":user_id,
      "email":email,
      "iat":now,
      "exp":exp
    }
    return jwt.encode(
        payload,settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )

def create_refresh_token(user_id: str, expires_delta: timedelta | None = None) -> tuple[str, str]:
    """Returns (token, jti). The jti is stored server-side for revocation."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    jti = str(uuid4())
    expire = now + (expires_delta or timedelta(days=settings.refresh_token_expire_days))
    payload: dict[str, Any] = {
        "sub": user_id,
        "jti": jti,
        "iat": now,
        "exp": expire,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm), jti

def decode_token(token:str):
    try:
        payload = jwt.decode(token,settings.jwt_secret_key,algorithms=[settings.jwt_algorithm])
        return payload
    except InvalidTokenError:
        return None