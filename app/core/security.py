import secrets
import jwt
from jwt.exceptions import InvalidKeyError
from passlib.context import CryptContext
from datetime import timedelta,datetime,timezone

from app.core.config import get_settings

settings = get_settings()

pwd_context = CryptContext(schemes=["pbkdf2_sha256"],deprecated="auto")

def _generate_code() -> str:
  return f"{secrets.randbelow(1_000_000):06d}"

def hash_password(password:str) -> str:
    return pwd_context.hash(password)

def verify_password(password:str,exist_password:str) -> bool:
    return pwd_context.verify(password,exist_password)


def create_access_token(userd_id:str,email:str,expire_delta: timedelta|None=None) -> str:
    now = datetime.now(timezone.utc)
    exp = now + (expire_delta or timedelta(minutes=settings.expire_access_token))
    payload : dict[str,str] = {
      "userId":userd_id,
      "sub":userd_id,
      "email":email,
      "iat":now,
      "exp":exp
    }
    return jwt.encode(
        payload,settings.jwt_secret_key,
        algorithm=settings.algorithm_secret_key
    )

def decode_token(token:str):
    try:
        payload = jwt.decode(token)
        return payload
    except InvalidKeyError:
        return None