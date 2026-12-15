from datetime import datetime, timedelta, timezone
from jose import jwt, JWTError
from pwdlib import PasswordHash

from backend.core.config import settings

passwordHash=PasswordHash.recommended()

def hash_password(password:str)->str:
    return passwordHash.hash(password)

def verify_password(plain_pass:str,hash_pass:str)->bool:
    return passwordHash.verify(plain_pass,hash_pass)

def create_access_token(date:dict)->str:
    """Creating access token using JWT."""
    to_encode=date.copy()

    expiry=datetime.now(timezone.utc)+timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MIN
    )
    to_encode.update({"exp":expiry})

    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

def decode_access_token(token:str):
    """Verify and Decode a JWT access token."""
    try:
        return jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
    except JWTError:
        return None