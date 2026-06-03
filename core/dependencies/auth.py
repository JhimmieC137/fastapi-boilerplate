from datetime import datetime, timedelta
from typing import Annotated, Optional, Any

from jose import jwt, JWTError, ExpiredSignatureError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from core.config import settings
from core.dependencies.sessions import get_db
from core.exceptions.auth import DecodeTokenException, ExpiredTokenException


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/token")
oauth2_scheme_optional = OAuth2PasswordBearer(tokenUrl="api/v1/auth/token", auto_error=False)


class TokenHelper:
    @staticmethod
    def encode(data: dict, expire_period: int = None) -> str:
        if expire_period is None:
            expire_period = settings.ACCESS_TOKEN_EXPIRE_HOURS * 3600
        return jwt.encode(
            {**data, "exp": datetime.utcnow() + timedelta(seconds=expire_period)},
            key=settings.SECRET_KEY,
            algorithm=settings.ALGORITHM,
        )

    @staticmethod
    def decode(token: str) -> dict:
        try:
            return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        except ExpiredSignatureError:
            raise ExpiredTokenException
        except (JWTError, Exception):
            raise DecodeTokenException

    @staticmethod
    def decode_expired_token(token: str) -> dict:
        try:
            return jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM],
                options={"verify_exp": False},
            )
        except JWTError:
            raise DecodeTokenException


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Session = Depends(get_db),
) -> Any:
    """
    Decode the JWT and return the matching user object.
    Replace the import below with your own User model once defined.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = TokenHelper.decode(token)
        user_id = payload.get("user_id")
        email = payload.get("email")
        if not user_id and not email:
            raise credentials_exception
    except (JWTError, ValueError):
        raise credentials_exception

    # TODO: replace with your User model lookup, e.g.:
    # from services.users.models import User
    # user = db.query(User).filter(User.id == user_id).first()
    # if user is None:
    #     raise credentials_exception
    # return user

    raise NotImplementedError("Implement get_current_user: plug in your User model lookup here.")


async def get_current_user_optional(
    db: Session = Depends(get_db),
    token: Optional[str] = Depends(oauth2_scheme_optional),
) -> Optional[Any]:
    if not token:
        return None
    try:
        return await get_current_user(token, db)
    except (HTTPException, ExpiredTokenException, DecodeTokenException, NotImplementedError):
        return None


def create_access_token(data: dict) -> str:
    return TokenHelper.encode(data)
