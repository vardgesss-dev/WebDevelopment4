from pydantic import BaseModel, ConfigDict, Field, field_validator


class UserRegistrationSchema(BaseModel):
    username: str = Field(min_length=4, max_length=32)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=64)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        if "@" not in value:
            raise ValueError("Некорректный email")

        return value


class UserInfoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str


class UserLoginSchema(BaseModel):
    username: str
    password: str


class AccessTokenSchema(BaseModel):
    access_token: str
    token_type: str
