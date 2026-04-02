from fastapi import Depends, HTTPException
from fastapi.concurrency import run_in_threadpool

from core.security import create_access_token, verify_password
from repositories import UserRepository
from schemas import AccessTokenSchema, UserLoginSchema, UserRegistrationSchema


class UserService:
    def __init__(self, repository: UserRepository = Depends()):
        self.repo = repository

    async def create_user(self, user: UserRegistrationSchema):
        if await self.repo.get_by_username(user.username):
            raise HTTPException(status_code=400, detail="User already exists")

        if await self.repo.get_by_email(user.email):
            raise HTTPException(status_code=400, detail="User already exists")

        return await self.repo.create(user)

    async def get_user_by_username(self, username: str):
        db_user = await self.repo.get_by_username(username)
        if not db_user:
            raise HTTPException(status_code=404, detail="User does not exist")

        return db_user

    async def authenticate_user(self, credentials: UserLoginSchema) -> AccessTokenSchema:
        db_user = await self.get_user_by_username(credentials.username)
        is_valid_password = await run_in_threadpool(
            verify_password,
            credentials.password,
            db_user.hashed_password,
        )

        if not is_valid_password:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = create_access_token({
            "sub": db_user.username,
        })

        return AccessTokenSchema(access_token=token, token_type="bearer")
