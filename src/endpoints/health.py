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

from typing import Any

from fastapi import APIRouter, Depends

from controllers import health as health_controller  # pyrefly: ignore [missing-import]
from startup.env import Settings, get_settings  # pyrefly: ignore [missing-import]

router = APIRouter(prefix="/health", tags=["Health & Diagnostics"])


@router.get("/live")
def liveness() -> dict[str, Any]:
    """Kubernetes liveness probe: confirms the process is alive and responsive."""
    return health_controller.check_liveness()


@router.get("/ready")
def readiness(settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    """Kubernetes readiness probe: confirms the application is ready to accept traffic."""
    return health_controller.check_readiness(settings)
