from typing import List

from fastapi import APIRouter, Depends, File, UploadFile, status
from fastapi.responses import JSONResponse

from dependency import CurrentUserDep
from schemas import (
    CommentCreateSchema,
    CommentInfoSchema,
    TaskAvatarUploadSchema,
    TaskCreateSchema,
    TaskInfoSchema,
    TaskUpdateSchema,
)
from services import CommentService, TaskService


router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreateSchema,
    current_user: CurrentUserDep,
    service: TaskService = Depends(),
) -> TaskInfoSchema:
    return await service.create_task(payload, current_user.id)


@router.get("/")
async def get_tasks(
    current_user: CurrentUserDep,
    service: TaskService = Depends(),
) -> List[TaskInfoSchema]:
    return await service.get_tasks(current_user.id)


@router.get("/{task_id}")
async def get_task(
    task_id: int,
    current_user: CurrentUserDep,
    service: TaskService = Depends(),
) -> TaskInfoSchema:
    return await service.get_task(task_id, current_user.id)


@router.patch("/{task_id}")
async def update_task(
    task_id: int,
    payload: TaskUpdateSchema,
    current_user: CurrentUserDep,
    service: TaskService = Depends(),
) -> TaskInfoSchema:
    return await service.update_task(task_id, payload, current_user.id)


@router.delete("/{task_id}")
async def delete_task(
    task_id: int,
    current_user: CurrentUserDep,
    service: TaskService = Depends(),
) -> JSONResponse:
    await service.delete_task(task_id, current_user.id)

    return JSONResponse({"message": "Task deleted"}, status_code=status.HTTP_200_OK)


@router.post("/{task_id}/comments", status_code=status.HTTP_201_CREATED)
async def create_comment(
    task_id: int,
    payload: CommentCreateSchema,
    current_user: CurrentUserDep,
    service: CommentService = Depends(),
) -> CommentInfoSchema:
    return await service.create_comment(task_id, payload, current_user.id)


@router.get("/{task_id}/comments")
async def get_comments(
    task_id: int,
    current_user: CurrentUserDep,
    service: CommentService = Depends(),
) -> List[CommentInfoSchema]:
    return await service.get_comments(task_id, current_user.id)


@router.post("/{id}/upload-avatar", status_code=status.HTTP_200_OK)
async def upload_task_avatar(
    id: int,
    current_user: CurrentUserDep,
    file: UploadFile = File(...),
    service: TaskService = Depends(),
) -> TaskAvatarUploadSchema:
    avatar_url = await service.upload_avatar(id, current_user.id, file)
    return TaskAvatarUploadSchema(url=avatar_url)
