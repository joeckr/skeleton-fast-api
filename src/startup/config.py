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

import json
import os
from pathlib import Path
from typing import Any

# Base directory for resolving relative config paths
BASE_DIR = Path(__file__).resolve().parent.parent


def load_custom_config(config_path: str | Path | None = None) -> tuple[dict[str, Any], str | None]:
    """Search for, validate, and load custom configuration from config.json.

    Returns:
        tuple[dict[str, Any], str | None]: The custom configuration mapping and the resolved file path,
        or ({}, None) if no config file is found.
    """
    explicit = str(config_path).strip() if config_path else os.getenv("CONFIG_PATH", "").strip()
    if explicit:
        target = Path(explicit).expanduser()
        if not target.is_file():
            raise FileNotFoundError(f"Configuration file specified by CONFIG_PATH does not exist: '{explicit}'")
        candidates = [target]
    else:
        candidates = [
            Path("config.json"),
            BASE_DIR / "config.json",
            BASE_DIR.parent / "config.json",
        ]

    for candidate in candidates:
        if candidate.is_file():
            try:
                content = candidate.read_text(encoding="utf-8")
            except Exception as exc:
                raise ValueError(f"Could not read configuration file '{candidate}': {exc}") from exc

            try:
                parsed = json.loads(content)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON in configuration file '{candidate}' at line {exc.lineno}, "
                    f"column {exc.colno}: {exc.msg}"
                ) from exc

            if not isinstance(parsed, dict):
                raise ValueError(
                    f"Configuration file '{candidate}' must contain a JSON object, got {type(parsed).__name__}"
                )

            # If user scoped configuration under 'custom_config', extract that section
            if "custom_config" in parsed and isinstance(parsed["custom_config"], dict):
                custom_data = parsed["custom_config"]
            else:
                custom_data = parsed

            return custom_data, str(candidate.resolve())

    return {}, None
