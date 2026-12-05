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

"""Logging module providing a unified interface across different logger backends."""

from startup.env import Settings, settings  # pyrefly: ignore [missing-import]

from . import none  # pyrefly: ignore [missing-import]

LOGGER_HANDLERS = {
    "none": none,
}


def _get_active_handler(app_settings: Settings = settings):
    return LOGGER_HANDLERS.get(app_settings.log_mode, none)


def log_endpoint(
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    client_ip: str | None = None,
    request_id: str | None = None,
    app_settings: Settings = settings,
) -> None:
    """Log an incoming HTTP endpoint call using the active logging handler."""
    handler = _get_active_handler(app_settings)
    handler.log_endpoint(
        method=method,
        path=path,
        status_code=status_code,
        duration_ms=duration_ms,
        client_ip=client_ip,
        request_id=request_id,
    )


def log_auth(
    auth_mode: str,
    status: str,
    user_sub: str | None = None,
    reason: str | None = None,
    request_id: str | None = None,
    app_settings: Settings = settings,
) -> None:
    """Log an authentication event using the active logging handler."""
    handler = _get_active_handler(app_settings)
    handler.log_auth(
        auth_mode=auth_mode,
        status=status,
        user_sub=user_sub,
        reason=reason,
        request_id=request_id,
    )


def log_api(
    method: str,
    url: str,
    status_code: int,
    duration_ms: float,
    request_id: str | None = None,
    app_settings: Settings = settings,
) -> None:
    """Log an outbound third-party API call using the active logging handler."""
    handler = _get_active_handler(app_settings)
    handler.log_api(
        method=method,
        url=url,
        status_code=status_code,
        duration_ms=duration_ms,
        request_id=request_id,
    )


def log_cron(
    job_name: str,
    status: str,
    duration_ms: float,
    details: str | None = None,
    app_settings: Settings = settings,
) -> None:
    """Log a scheduled cron job execution using the active logging handler."""
    handler = _get_active_handler(app_settings)
    handler.log_cron(
        job_name=job_name,
        status=status,
        duration_ms=duration_ms,
        details=details,
    )


def log_error(
    error_type: str,
    message: str,
    status_code: int,
    request_id: str | None = None,
    details: str | None = None,
    app_settings: Settings = settings,
) -> None:
    """Log an application exception or error event using the active logging handler."""
    handler = _get_active_handler(app_settings)
    handler.log_error(
        error_type=error_type,
        message=message,
        status_code=status_code,
        request_id=request_id,
        details=details,
    )
