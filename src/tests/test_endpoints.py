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

from fastapi.testclient import TestClient


def test_test_endpoint(client: TestClient) -> None:
    """Test the /test diagnostic endpoint."""
    resp = client.get("/test")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["message"] == "Backend is reachable"
    assert "X-Request-ID" in resp.headers


def test_config_endpoint(client: TestClient) -> None:
    """Test the /config endpoint returns sanitized configuration."""
    resp = client.get("/config")
    assert resp.status_code == 200
    data = resp.json()
    assert data["app_name"] == "test-skeleton-fast-api"
    assert data["app_env"] == "test"
    assert data["auth_mode"] == "none"
    assert "basic_auth_password" not in data
    assert "password" not in str(data).lower()


def test_user_me_endpoint(client: TestClient) -> None:
    """Test the /me user profile endpoint."""
    resp = client.get("/me")
    assert resp.status_code == 200
    data = resp.json()
    assert "user" in data
    assert data["user"]["username"] == "anonymous"
    assert data["user"]["id"] == "anonymous"
