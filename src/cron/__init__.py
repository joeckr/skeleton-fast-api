# Copyright 2026 Joseph Christopher King
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import asyncio
from typing import Any

from logger import log_cron  # pyrefly: ignore [missing-import]
from startup.env import Settings, settings  # pyrefly: ignore [missing-import]

from .heartbeat import run_heartbeat  # pyrefly: ignore [missing-import]


async def _heartbeat_worker(app_settings: Settings) -> None:
    """Run the heartbeat job in a periodic loop according to configured interval."""
    while True:
        try:
            await run_heartbeat(app_settings)
        except Exception as exc:
            log_cron("heartbeat", "failed", 0.0, str(exc), app_settings)
        await asyncio.sleep(app_settings.cron_heartbeat_interval)


def start_cron_tasks(app_settings: Settings = settings) -> list[asyncio.Task[Any]]:
    """Spawn background asyncio tasks for all enabled scheduled jobs."""
    if not app_settings.cron_enabled:
        return []

    return [
        asyncio.create_task(_heartbeat_worker(app_settings), name="cron_heartbeat"),
    ]


async def stop_cron_tasks(tasks: list[asyncio.Task[Any]]) -> None:
    """Gracefully cancel and await all running background cron tasks."""
    for task in tasks:
        task.cancel()
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)
