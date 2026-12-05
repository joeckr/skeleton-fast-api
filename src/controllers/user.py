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


def format_user_profile(user: dict[str, Any]) -> dict[str, Any]:
    """Process and format the authenticated user profile."""
    return {
        "id": user.get("sub", "anonymous"),
        "username": user.get("username", user.get("preferred_username", "anonymous")),
        "auth_mode": user.get("auth_mode", "none"),
        "claims": {k: v for k, v in user.items() if k not in {"sub", "username", "auth_mode"}},
    }
