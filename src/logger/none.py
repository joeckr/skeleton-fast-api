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

import logging

logger = logging.getLogger("skeleton.console")


def log_endpoint(
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    client_ip: str | None = None,
    request_id: str | None = None,
) -> None:
    """Log incoming HTTP request execution details to the console."""
    extra = f"[{request_id}] " if request_id else ""
    ip = f"{client_ip} - " if client_ip else ""
    logger.info(f"{extra}{ip}{method} {path} -> {status_code} ({duration_ms:.2f}ms)")


def log_auth(
    auth_mode: str,
    status: str,
    user_sub: str | None = None,
    reason: str | None = None,
    request_id: str | None = None,
) -> None:
    """Log authentication attempts and outcomes to the console."""
    extra = f"[{request_id}] " if request_id else ""
    user = f"user='{user_sub}'" if user_sub else "anonymous"
    detail = f" - reason: {reason}" if reason else ""
    level = logging.INFO if status.lower() == "success" else logging.WARNING
    logger.log(
        level,
        f"{extra}AUTH [{auth_mode}] -> {status.upper()} ({user}){detail}",
    )


def log_api(
    method: str,
    url: str,
    status_code: int,
    duration_ms: float,
    request_id: str | None = None,
) -> None:
    """Log outbound third-party API requests to the console."""
    extra = f"[{request_id}] " if request_id else ""
    logger.info(f"{extra}OUTBOUND API {method} {url} -> {status_code} ({duration_ms:.2f}ms)")


def log_cron(
    job_name: str,
    status: str,
    duration_ms: float,
    details: str | None = None,
) -> None:
    """Log scheduled cron job execution details to the console."""
    level = logging.INFO if status.lower() == "success" else logging.ERROR
    extra = f" - {details}" if details else ""
    logger.log(
        level,
        f"CRON [{job_name}] -> {status.upper()} in {duration_ms:.2f}ms{extra}",
    )


def log_error(
    error_type: str,
    message: str,
    status_code: int,
    request_id: str | None = None,
    details: str | None = None,
) -> None:
    """Log an application exception or error event to the console."""
    extra = f"[{request_id}] " if request_id else ""
    detail_str = f" | Details: {details}" if details else ""
    logger.error(f"{extra}ERROR [{error_type}] -> HTTP {status_code}: {message}{detail_str}")
