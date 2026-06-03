from typing import List, Any
from fastapi import Depends, HTTPException, status

from core.dependencies.auth import get_current_user


def require_roles(allowed_roles: List[str]):
    """
    Dependency factory for role-based access control.

    Usage:
        @router.get("/admin")
        async def admin_only(user = Depends(require_roles(["ADMIN", "SUPER_ADMIN"]))):
            ...
    """
    async def check_role(current_user: Any = Depends(get_current_user)) -> Any:
        role = getattr(current_user, "role", None)
        role_value = role.value if hasattr(role, "value") else role
        if role_value not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {allowed_roles}",
            )
        return current_user

    return check_role


class PermissionDependency:
    """
    Multi-check permission dependency.

    Usage:
        dependencies=[Depends(PermissionDependency([IsAuthenticated, IsAdmin]))]
    """

    def __init__(self, permissions: List):
        self.permissions = permissions

    async def __call__(self, current_user: Any = Depends(get_current_user)):
        for permission in self.permissions:
            if not await permission.has_permission(current_user):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Insufficient permissions",
                )
        return current_user


class IsAuthenticated:
    @staticmethod
    async def has_permission(user: Any) -> bool:
        return user is not None


class IsAdmin:
    """User role must be ADMIN or SUPER_ADMIN — adjust role names to match your enum."""
    @staticmethod
    async def has_permission(user: Any) -> bool:
        role = getattr(user, "role", None)
        role_value = role.value if hasattr(role, "value") else role
        return role_value in ("ADMIN", "SUPER_ADMIN")


class IsVerified:
    @staticmethod
    async def has_permission(user: Any) -> bool:
        return getattr(user, "is_verified", False)


class AllowAll:
    @staticmethod
    async def has_permission(user: Any = None) -> bool:
        return True
