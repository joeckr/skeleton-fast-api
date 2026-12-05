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

from fastapi import FastAPI

from startup.auth import setup_auth
from startup.cors import setup_cors
from startup.cron import lifespan
from startup.endpoints import setup_endpoints
from startup.env import Settings, get_settings
from startup.errors import setup_errors
from startup.limits import setup_limits
from startup.logging import setup_logging


def create_app(app_settings: Settings | None = None) -> FastAPI:
    """Application factory for configuring FastAPI instances."""
    cfg = app_settings or get_settings()
    app = FastAPI(
        title=cfg.app_name,
        debug=cfg.debug,
        lifespan=lifespan,
    )
    app.state.settings = cfg
    if app_settings:
        app.dependency_overrides[get_settings] = lambda: app_settings

    setup_errors(app, app_settings=cfg)
    setup_auth(app, app_settings=cfg)
    setup_limits(app, app_settings=cfg)
    setup_logging(app, app_settings=cfg)
    setup_cors(app, app_settings=cfg)
    setup_endpoints(app)

    if cfg.config_file_loaded:
        import logging

        logging.getLogger("skeleton").info("Loaded configuration from %s", cfg.config_file_loaded)

    return app


app = create_app()
