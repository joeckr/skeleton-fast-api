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
import sys
import time
import uuid
from collections.abc import Callable

from fastapi import FastAPI, Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from logger import log_endpoint  # pyrefly: ignore [missing-import]
from startup.env import Settings, settings


def configure_logger(app_settings: Settings = settings) -> None:
    """Configure base console logging format and log levels based on environment settings."""
    log_format = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    logging.basicConfig(
        level=getattr(logging, app_settings.log_level.upper(), logging.INFO),
        format=log_format,
        handlers=[logging.StreamHandler(sys.stdout)],
        force=True,
    )
    logging.getLogger("skeleton").setLevel(getattr(logging, app_settings.log_level.upper(), logging.INFO))


class LoggingMiddleware(BaseHTTPMiddleware):
    """Middleware for tracking request latency, request IDs, and logging endpoint metrics."""

    def __init__(self, app: FastAPI, app_settings: Settings = settings):
        super().__init__(app)
        self.settings = app_settings

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Extract incoming X-Request-ID or generate a new correlation ID
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id

        start_time = time.perf_counter()

        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = (time.perf_counter() - start_time) * 1000
            log_endpoint(
                method=request.method,
                path=request.url.path,
                status_code=500,
                duration_ms=duration_ms,
                client_ip=request.client.host if request.client else None,
                request_id=request_id,
                app_settings=self.settings,
            )
            raise exc

        duration_ms = (time.perf_counter() - start_time) * 1000

        # Inject X-Request-ID into outgoing response headers
        response.headers["X-Request-ID"] = request_id

        # Log endpoint outcome
        log_endpoint(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration_ms,
            client_ip=request.client.host if request.client else None,
            request_id=request_id,
            app_settings=self.settings,
        )

        return response


def setup_logging(app: FastAPI, app_settings: Settings = settings) -> None:
    """Initialize logging configuration and register the LoggingMiddleware."""
    configure_logger(app_settings)
    app.add_middleware(LoggingMiddleware, app_settings=app_settings)
