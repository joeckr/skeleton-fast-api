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
from typing import Any

from startup.env import Settings  # pyrefly: ignore [missing-import]

START_TIME = time.time()


def check_liveness() -> dict[str, Any]:
    """Evaluate process liveness for Kubernetes / health monitors."""
    return {
        "status": "alive",
        "uptime_seconds": int(time.time() - START_TIME),
    }


def check_readiness(app_settings: Settings) -> dict[str, Any]:
    """Evaluate application readiness to receive traffic."""
    return {
        "status": "ready",
        "app_name": app_settings.app_name,
        "environment": app_settings.app_env,
    }
