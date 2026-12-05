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

from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from startup.config import load_custom_config

# Base directory for resolving relative paths (e.g., locating .env files)
BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    # --- Basic Configuration ---
    app_name: str = Field(
        default="skeleton-fast-api",
        description="Name of the application",
    )
    app_env: Literal["dev", "staging", "prod", "test"] = Field(
        default="dev",
        description="Current deployment environment",
    )
    debug: bool = Field(
        default=False,
        description="Toggle debug mode and verbose logging",
    )
    host: str = Field(
        default="0.0.0.0",
        description="Bind host address",
    )
    port: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="Bind port number",
    )

    # --- CORS Configuration ---
    allowed_origins: list[str] = Field(
        default=["*"],
        description="List of allowed CORS origins",
    )

    # --- Authentication Configuration ---
    auth_mode: Literal["none", "basic", "oidc"] = Field(
        default="none",
        description="Active authentication provider ('none', 'basic', or 'oidc')",
    )

    # Basic Auth (Container / Local testing)
    basic_auth_username: str = Field(
        default="admin",
        description="Username for HTTP Basic authentication",
    )
    basic_auth_password: SecretStr = Field(
        default=SecretStr("admin"),
        description="Password for HTTP Basic authentication",
    )

    # OIDC Auth
    oidc_issuer_url: str = Field(
        default="",
        description="OIDC issuer URL (e.g., https://auth.example.com/realms/myrealm)",
    )
    oidc_client_id: str = Field(
        default="",
        description="OIDC client ID / audience expected in tokens",
    )
    oidc_algorithms: list[str] = Field(
        default=["RS256"],
        description="Allowed JWT algorithms for OIDC validation",
    )
    oidc_ssl: bool = Field(
        default=True,
        description="Whether to validate OIDC SSL certificates.",
    )

    # --- Logging Configuration ---
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Application logging level",
    )
    log_mode: Literal["none"] = Field(
        default="none",
        description="Active logging destination / backend ('none' for console stdout)",
    )

    # --- Cron / Scheduled Jobs Configuration ---
    cron_enabled: bool = Field(
        default=True,
        description="Enable or disable background scheduled jobs",
    )
    cron_heartbeat_interval: int = Field(
        default=60,
        ge=1,
        description="Interval in seconds for the heartbeat cron job",
    )

    # --- Payload / Request Size Limits ---
    max_request_size: int = Field(
        default=10_485_760,
        ge=1,
        description="Global fallback maximum request payload size in bytes (default 10MB)",
    )
    max_json_size: int = Field(
        default=1_048_576,
        ge=1,
        description="Maximum JSON request payload size in bytes (default 1MB)",
    )
    max_upload_size: int = Field(
        default=20_971_520,
        ge=1,
        description="Maximum multipart form and document upload size in bytes (default 20MB)",
    )

    # --- JSON Configuration File ---
    config_path: str | None = Field(
        default=None,
        description="Explicit path to JSON configuration file",
    )
    config_file_loaded: str | None = Field(
        default=None,
        description="Resolved path of JSON configuration file loaded at startup, if found",
    )
    custom_config: dict[str, Any] = Field(
        default_factory=dict,
        description="Arbitrary nested custom configuration loaded from config.json",
    )

    model_config = SettingsConfigDict(
        env_file=(".env", BASE_DIR / ".env", BASE_DIR.parent / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    def model_post_init(self, context: Any) -> None:
        super().model_post_init(context)
        if not self.custom_config:
            loaded_data, loaded_file = load_custom_config(self.config_path)
            self.custom_config = loaded_data
            self.config_file_loaded = loaded_file

    @property
    def is_production(self) -> bool:
        return self.app_env == "prod"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
