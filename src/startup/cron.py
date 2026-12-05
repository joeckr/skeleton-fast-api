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

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI

from cron import start_cron_tasks, stop_cron_tasks  # pyrefly: ignore [missing-import]
from startup.env import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[dict[str, Any]]:
    """Manage FastAPI lifespan: start background cron jobs on startup and cancel on shutdown."""
    app_settings = getattr(app.state, "settings", None) or settings
    tasks = start_cron_tasks(app_settings)
    try:
        yield {"cron_tasks": tasks}
    finally:
        await stop_cron_tasks(tasks)
