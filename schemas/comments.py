from pydantic import BaseModel, ConfigDict, Field


class CommentCreateSchema(BaseModel):
    content: str = Field(min_length=1, max_length=1000)


class CommentInfoSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    task_id: int
