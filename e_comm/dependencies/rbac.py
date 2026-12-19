from fastapi import Depends, HTTPException, status

from e_comm.api.endpoints.auth import get_current_user


def require_roles(*allowed_roles: str):

    def role_checker(
        current_user=Depends(get_current_user)
    ):

        user_role = current_user.role.name

        if user_role not in allowed_roles:

            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this resource"
            )

        return current_user

    return role_checker