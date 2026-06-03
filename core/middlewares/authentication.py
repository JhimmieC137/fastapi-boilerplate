from typing import Optional, Tuple
from core.dependencies.auth import TokenHelper

from jose import jwt, JWTError
from starlette.authentication import AuthenticationBackend
from starlette.middleware.authentication import (
    AuthenticationMiddleware as BaseAuthenticationMiddleware,
)
from starlette.requests import HTTPConnection

from core.config import settings
from services.users.schemas import BaseUser


class AuthBackend(AuthenticationBackend):
    """
    Authentication backend for Starlette middleware
    
    Checks for JWT token in Authorization header and validates it
    """
    async def authenticate(
        self, conn: HTTPConnection
    ) -> Tuple[bool, Optional[BaseUser]]:
        current_user = BaseUser()
        authorization: str = conn.headers.get("Authorization")
        
        if not authorization:
            return False, current_user

        try:
            scheme, credentials = authorization.split(" ")
            if scheme.lower() != "bearer":
                return False, current_user
        except ValueError:
            return False, current_user

        if not credentials:
            return False, current_user

        try:
            payload = TokenHelper.decode(credentials)
            user_id = payload.get("user_id") or payload.get("id")
            email = payload.get("email")
            role = payload.get("role")
            
            if user_id:
                current_user.id = user_id
            if email:
                current_user.email = email
            if role:
                current_user.role = role
                
        except (JWTError, Exception):
            return False, current_user

        return True, current_user


class AuthenticationMiddleware(BaseAuthenticationMiddleware):
    pass
