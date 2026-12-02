import asyncio
from types import SimpleNamespace

import pytest

from app import main


@pytest.mark.parametrize(
    ("database_url", "test_database_url", "should_start"),
    [
        ("postgresql://localhost/learnsync", "postgresql://localhost/learnsync_test", True),
        ("postgresql://localhost/learnsync_test", "postgresql://localhost/learnsync_test", False),
    ],
)
def test_calendar_automation_only_skips_the_test_database(
        monkeypatch, database_url, test_database_url, should_start):
    monkeypatch.setattr(main, "settings", lambda: SimpleNamespace(
        database_url=database_url, test_database_url=test_database_url))
    tasks = []
    create_task = asyncio.create_task

    def track_task(coroutine):
        task = create_task(coroutine)
        tasks.append(task)
        return task

    async def wait_forever():
        await asyncio.Event().wait()

    monkeypatch.setattr(main.asyncio, "create_task", track_task)
    monkeypatch.setattr(main, "calendar_automation", wait_forever)

    async def run_lifespan():
        async with main.lifespan(None):
            await asyncio.sleep(0)

    asyncio.run(run_lifespan())
    assert bool(tasks) is should_start
