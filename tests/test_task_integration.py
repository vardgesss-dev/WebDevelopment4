import asyncio
import os
import unittest
from pathlib import Path

TEST_DB_PATH = Path(__file__).resolve().parent / "test_task_manager.db"
os.environ["DB_URL"] = f"sqlite+aiosqlite:///{TEST_DB_PATH.as_posix()}"
os.environ.setdefault("APP_ENV", "test")

from fastapi.testclient import TestClient
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from dependency import get_current_user
from core.database import Base, get_db
from main import app
from models import Task, User


class CreateTaskIntegrationTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        TEST_DB_PATH.unlink(missing_ok=True)
        cls.engine = create_async_engine(
            os.environ["DB_URL"],
            connect_args={"check_same_thread": False},
        )
        cls.TestingSessionLocal = async_sessionmaker(
            autocommit=False,
            autoflush=False,
            expire_on_commit=False,
            bind=cls.engine,
        )

        asyncio.run(cls._setup_database())

        async def override_get_db():
            async with cls.TestingSessionLocal() as db:
                yield db

        async def override_current_user():
            return User(
                id=cls.user_id,
                username="tester",
                email="tester@example.com",
                hashed_password="hashed-password",
            )

        app.dependency_overrides[get_db] = override_get_db
        app.dependency_overrides[get_current_user] = override_current_user
        cls.client_manager = TestClient(app)
        cls.client = cls.client_manager.__enter__()

    @classmethod
    async def _setup_database(cls):
        async with cls.engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
            await connection.run_sync(Base.metadata.create_all)

        async with cls.TestingSessionLocal() as db:
            user = User(
                username="tester",
                email="tester@example.com",
                hashed_password="hashed-password",
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            cls.user_id = user.id

    @classmethod
    def tearDownClass(cls):
        cls.client_manager.__exit__(None, None, None)
        app.dependency_overrides.clear()
        asyncio.run(cls._teardown_database())
        TEST_DB_PATH.unlink(missing_ok=True)

    @classmethod
    async def _teardown_database(cls):
        async with cls.engine.begin() as connection:
            await connection.run_sync(Base.metadata.drop_all)
        await cls.engine.dispose()

    def setUp(self):
        asyncio.run(self._clear_tasks())

    async def _clear_tasks(self):
        async with self.TestingSessionLocal() as db:
            await db.execute(delete(Task))
            await db.commit()

    async def _get_saved_task(self) -> Task:
        async with self.TestingSessionLocal() as db:
            result = await db.execute(select(Task))
            return result.scalar_one()

    def test_create_task_returns_created_task_and_saves_it_to_database(self):
        response = self.client.post(
            "/v1/tasks/",
            json={
                "title": "Create integration test",
                "description": "Check task creation through API",
            },
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.json(),
            {
                "id": 1,
                "title": "Create integration test",
                "description": "Check task creation through API",
                "is_done": False,
                "avatar_url": None,
                "owner_id": self.user_id,
            },
        )

        task = asyncio.run(self._get_saved_task())
        self.assertEqual(task.title, "Create integration test")
        self.assertEqual(task.description, "Check task creation through API")
        self.assertFalse(task.is_done)
        self.assertIsNone(task.avatar_url)
        self.assertEqual(task.owner_id, self.user_id)
