from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.requests import Request

from core.security import decode_access_token
from models import User
from repositories import UserRepository


async def get_current_user(
    request: Request,
    repository: UserRepository = Depends(UserRepository),
) -> User:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")

    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")

    username = payload.get("sub")
    if not username:
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await repository.get_by_username(username)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]
