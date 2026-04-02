import uuid
from pathlib import Path

from fastapi import Depends, UploadFile

from core.exceptions import TaskNotFound
from core.storage import MinioStorage, get_storage
from repositories import TaskRepository
from schemas import TaskCreateSchema, TaskUpdateSchema


class TaskService:
    def __init__(
        self,
        repository: TaskRepository = Depends(),
        storage: MinioStorage = Depends(get_storage),
    ):
        self.repo = repository
        self.storage = storage

    async def create_task(self, payload: TaskCreateSchema, owner_id: int):
        return await self.repo.create(payload, owner_id)

    async def get_tasks(self, owner_id: int):
        return await self.repo.get_all_by_owner(owner_id)

    async def get_task(self, task_id: int, owner_id: int):
        db_task = await self.repo.get_by_id_and_owner(task_id, owner_id)
        if not db_task:
            raise TaskNotFound(task_id)

        return db_task

    async def update_task(self, task_id: int, payload: TaskUpdateSchema, owner_id: int):
        db_task = await self.get_task(task_id, owner_id)
        return await self.repo.update(db_task, payload)

    async def delete_task(self, task_id: int, owner_id: int):
        db_task = await self.get_task(task_id, owner_id)
        await self.repo.delete(db_task)

    async def upload_avatar(self, task_id: int, owner_id: int, file: UploadFile) -> str:
        db_task = await self.get_task(task_id, owner_id)
        filename = Path(file.filename or "avatar.bin").name.replace(" ", "_")
        key = f"tasks/{task_id}/avatars/{uuid.uuid4()}_{filename}"
        content = await file.read()
        avatar_url = await self.storage.upload(
            content,
            key,
            file.content_type or "application/octet-stream",
        )
        await self.repo.set_avatar_url(db_task, avatar_url)

        return avatar_url
