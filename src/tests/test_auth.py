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

import base64

from fastapi.testclient import TestClient


def test_auth_none_mode_permits_access(client: TestClient) -> None:
    """When auth_mode is none, all endpoints should permit access without credentials."""
    resp = client.get("/me")
    assert resp.status_code == 200
    data = resp.json()
    assert "user" in data
    assert data["user"]["auth_mode"] == "none"
    assert data["user"]["username"] == "anonymous"


def test_basic_auth_unauthenticated_rejected(basic_client: TestClient) -> None:
    """When auth_mode is basic, unauthenticated requests to protected endpoints receive 401."""
    resp = basic_client.get("/me")
    assert resp.status_code == 401
    assert "WWW-Authenticate" in resp.headers


def test_basic_auth_invalid_credentials_rejected(basic_client: TestClient) -> None:
    """When auth_mode is basic, invalid credentials receive 401."""
    invalid_creds = base64.b64encode(b"wronguser:wrongpass").decode("utf-8")
    headers = {"Authorization": f"Basic {invalid_creds}"}
    resp = basic_client.get("/me", headers=headers)
    assert resp.status_code == 401


def test_basic_auth_valid_credentials_accepted(basic_client: TestClient) -> None:
    """When auth_mode is basic, valid credentials return 200 and user payload."""
    valid_creds = base64.b64encode(b"testadmin:testpass").decode("utf-8")
    headers = {"Authorization": f"Basic {valid_creds}"}
    resp = basic_client.get("/me", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "user" in data
    assert data["user"]["username"] == "testadmin"
    assert data["user"]["id"] == "testadmin"
    assert data["user"]["auth_mode"] == "basic"


def test_cors_preflight_bypasses_auth(basic_client: TestClient) -> None:
    """OPTIONS preflight requests should not require authentication even in basic auth mode."""
    headers = {
        "Origin": "http://localhost:3000",
        "Access-Control-Request-Method": "GET",
    }
    resp = basic_client.options("/me", headers=headers)
    assert resp.status_code == 200
