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

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from main import create_app
from startup.env import Settings


@pytest.fixture
def none_settings() -> Settings:
    return Settings(
        app_name="test-skeleton-fast-api",
        app_env="test",
        debug=False,
        auth_mode="none",
        cron_enabled=False,
    )


@pytest.fixture
def basic_settings() -> Settings:
    return Settings(
        app_name="test-skeleton-fast-api",
        app_env="test",
        debug=False,
        auth_mode="basic",
        basic_auth_username="testadmin",
        basic_auth_password=SecretStr("testpass"),
        cron_enabled=False,
    )


@pytest.fixture
def client(none_settings: Settings) -> Generator[TestClient]:
    app = create_app(none_settings)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def basic_client(basic_settings: Settings) -> Generator[TestClient]:
    app = create_app(basic_settings)
    with TestClient(app) as test_client:
        yield test_client
