from fastapi import APIRouter, Depends, Response, status

from schemas import UserRegistrationSchema
from schemas.users import AccessTokenSchema, UserInfoSchema, UserLoginSchema
from services import UserService


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register_user(
    user: UserRegistrationSchema,
    service: UserService = Depends(),
) -> UserInfoSchema:
    return await service.create_user(user)


@router.post("/login", status_code=status.HTTP_200_OK)
async def login_user(
    response: Response,
    credentials: UserLoginSchema,
    service: UserService = Depends(),
) -> AccessTokenSchema:
    token = await service.authenticate_user(credentials)
    response.set_cookie(key="access_token", value=token.access_token, httponly=True)

    return token
