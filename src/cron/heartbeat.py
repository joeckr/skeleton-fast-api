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

import time

from logger import log_cron  # pyrefly: ignore [missing-import]
from startup.env import Settings  # pyrefly: ignore [missing-import]

# Record process start time to compute uptime
PROCESS_START_TIME = time.time()


async def run_heartbeat(app_settings: Settings) -> None:
    """Execute the heartbeat diagnostic cron job."""
    start = time.perf_counter()
    try:
        uptime_seconds = int(time.time() - PROCESS_START_TIME)
        duration_ms = (time.perf_counter() - start) * 1000
        log_cron(
            job_name="heartbeat",
            status="success",
            duration_ms=duration_ms,
            details=f"Uptime: {uptime_seconds}s | Environment: {app_settings.app_env}",
            app_settings=app_settings,
        )
    except Exception as exc:
        duration_ms = (time.perf_counter() - start) * 1000
        log_cron(
            job_name="heartbeat",
            status="failed",
            duration_ms=duration_ms,
            details=str(exc),
            app_settings=app_settings,
        )
