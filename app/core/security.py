from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["pbkdf2_sha256"],deprecated="auto")

def hash_password(password:str) -> str:
    return pwd_context.hash(password)

def verify_password(password:str,exist_password:str) -> bool:
    return pwd_context.verify(password,exist_password)