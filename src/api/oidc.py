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

import ssl
import time
from functools import lru_cache

import httpx
from jwt import PyJWKClient

from logger import log_api  # pyrefly: ignore [missing-import]


@lru_cache(maxsize=4)
def get_jwks_client(issuer_url: str, ssl_verify: bool = True) -> PyJWKClient:
    issuer = issuer_url.rstrip("/")
    discovery_url = f"{issuer}/.well-known/openid-configuration"

    start_time = time.perf_counter()
    status_code = 0
    try:
        with httpx.Client(verify=ssl_verify, timeout=10.0) as client:
            response = client.get(discovery_url)
            status_code = response.status_code
            response.raise_for_status()
            jwks_uri = response.json().get("jwks_uri")
    except Exception as exc:
        if hasattr(exc, "response") and exc.response:
            status_code = exc.response.status_code
        jwks_uri = f"{issuer}/.well-known/jwks.json"
    finally:
        duration_ms = (time.perf_counter() - start_time) * 1000
        log_api(
            method="GET",
            url=discovery_url,
            status_code=status_code,
            duration_ms=duration_ms,
        )

    ssl_context = None
    if not ssl_verify:
        ssl_context = ssl.create_default_context()
        ssl_context.check_hostname = False
        ssl_context.verify_mode = ssl.CERT_NONE

    return PyJWKClient(
        jwks_uri,
        cache_keys=True,
        ssl_context=ssl_context,
    )
