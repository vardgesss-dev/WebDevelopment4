from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from models import Task
from schemas import TaskCreateSchema, TaskUpdateSchema


class TaskRepository:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db

    async def create(self, payload: TaskCreateSchema, owner_id: int) -> Task:
        db_task = Task(**payload.model_dump(), owner_id=owner_id)
        self.db.add(db_task)
        await self.db.commit()
        await self.db.refresh(db_task)

        return db_task

    async def get_all_by_owner(self, owner_id: int) -> list[Task]:
        result = await self.db.execute(select(Task).where(Task.owner_id == owner_id))
        return list(result.scalars().all())

    async def get_by_id_and_owner(self, task_id: int, owner_id: int) -> Task | None:
        result = await self.db.execute(
            select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
        )
        return result.scalar_one_or_none()

    async def update(self, task: Task, payload: TaskUpdateSchema) -> Task:
        update_data = payload.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(task, key, value)

        await self.db.commit()
        await self.db.refresh(task)

        return task

    async def set_avatar_url(self, task: Task, avatar_url: str) -> Task:
        task.avatar_url = avatar_url
        await self.db.commit()
        await self.db.refresh(task)

        return task

    async def delete(self, task: Task) -> None:
        await self.db.delete(task)
        await self.db.commit()
