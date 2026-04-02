from pydantic import BaseModel, ConfigDict, Field


class TaskCreateSchema(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)


class TaskUpdateSchema(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = Field(default=None, max_length=1000)
    is_done: bool | None = None


class TaskInfoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    is_done: bool
    avatar_url: str | None = None
    owner_id: int


class TaskAvatarUploadSchema(BaseModel):
    url: str
