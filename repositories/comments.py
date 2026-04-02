from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from models import Comment
from schemas import CommentCreateSchema


class CommentRepository:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db

    async def create(self, payload: CommentCreateSchema, task_id: int) -> Comment:
        db_comment = Comment(**payload.model_dump(), task_id=task_id)
        self.db.add(db_comment)
        await self.db.commit()
        await self.db.refresh(db_comment)

        return db_comment

    async def get_all_by_task(self, task_id: int) -> list[Comment]:
        result = await self.db.execute(select(Comment).where(Comment.task_id == task_id))
        return list(result.scalars().all())
