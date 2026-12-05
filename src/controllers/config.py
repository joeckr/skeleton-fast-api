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

from startup.env import Settings  # pyrefly: ignore [missing-import]


def get_public_config(app_settings: Settings) -> dict[str, Any]:
    """Build safe runtime configuration for frontend applications."""

    return {"app_name": app_settings.app_name, "app_env": app_settings.app_env, "auth_mode": app_settings.auth_mode}
