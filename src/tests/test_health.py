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


def test_liveness_probe(client: TestClient) -> None:
    """Verify the Kubernetes liveness probe returns HTTP 200 with alive status."""
    response = client.get("/health/live")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "alive"
    assert "uptime_seconds" in data
    assert "X-Request-ID" in response.headers


def test_readiness_probe(client: TestClient) -> None:
    """Verify the Kubernetes readiness probe returns HTTP 200 with ready status and env info."""
    response = client.get("/health/ready")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ready"
    assert data["environment"] == "test"
    assert data["app_name"] == "test-skeleton-fast-api"


def test_health_probes_bypass_authentication(basic_client: TestClient) -> None:
    """Verify Kubernetes health probes bypass authentication even when basic auth is enabled."""
    live_resp = basic_client.get("/health/live")
    assert live_resp.status_code == 200
    assert live_resp.json()["status"] == "alive"

    ready_resp = basic_client.get("/health/ready")
    assert ready_resp.status_code == 200
    assert ready_resp.json()["status"] == "ready"
