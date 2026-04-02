from fastapi import Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    def __init__(self, status_code: int, code: str, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(message)


class TaskNotFound(AppException):
    def __init__(self, task_id: int):
        super().__init__(
            status_code=404,
            code="TASK_NOT_FOUND",
            message=f"Задача с id={task_id} не найдена",
        )


class CommentNotFound(AppException):
    def __init__(self, comment_id: int):
        super().__init__(
            status_code=404,
            code="COMMENT_NOT_FOUND",
            message=f"Комментарий с id={comment_id} не найден",
        )


async def app_exception_handler(_: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
            }
        },
    )
