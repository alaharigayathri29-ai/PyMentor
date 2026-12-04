from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
import bcrypt
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from app.models.models import User
from app.config import settings


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8")[:72], hashed.encode("utf-8"))
    except Exception:
        return False


def get_password_hash(password: str) -> str:
    pwd_bytes = password.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(pwd_bytes, salt).decode("utf-8")


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    clean = (username or "").strip()
    if not clean:
        return None
    return db.query(User).filter(func.lower(User.username) == clean.lower()).first()


def get_user_by_identifier(db: Session, identifier: str) -> Optional[User]:
    """Lookup user case-insensitively by username or email."""
    clean = (identifier or "").strip()
    if not clean:
        return None
    lowered = clean.lower()
    return (
        db.query(User)
        .filter(or_(func.lower(User.username) == lowered, func.lower(User.email) == lowered))
        .first()
    )


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def authenticate_user(db: Session, username: str, password: str) -> Optional[User]:
    user = get_user_by_identifier(db, username)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
