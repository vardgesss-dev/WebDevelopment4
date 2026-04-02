import unittest
from unittest.mock import AsyncMock, Mock

from schemas import TaskCreateSchema
from services.tasks import TaskService


class TaskServiceCreateTaskTestCase(unittest.IsolatedAsyncioTestCase):
    async def test_create_task_calls_repository_with_payload_and_owner_id(self):
        repository = Mock()
        repository.create = AsyncMock()
        payload = TaskCreateSchema(title="Prepare homework", description="Check service")
        expected_task = {"id": 1, "title": payload.title}
        repository.create.return_value = expected_task

        service = TaskService(repository=repository, storage=Mock())

        result = await service.create_task(payload, owner_id=42)

        repository.create.assert_awaited_once_with(payload, 42)
        self.assertEqual(result, expected_task)
