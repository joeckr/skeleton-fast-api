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

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from controllers.config import get_public_config  # pyrefly: ignore [missing-import]
from startup.env import Settings, get_settings

router = APIRouter(tags=["Configuration"])


class FrontendConfigResponse(BaseModel):
    app_name: str = Field(description="Name of the application")
    app_env: str = Field(description="Current deployment environment (dev, staging, prod, test)")
    auth_mode: str = Field(description="Active authentication mode (none, basic, oidc)")


@router.get(
    "/config",
    response_model=FrontendConfigResponse,
    summary="Get public application configuration for frontend bootstrapping",
)
def get_frontend_config(settings: Settings = Depends(get_settings)) -> FrontendConfigResponse:
    config_data = get_public_config(settings)
    return FrontendConfigResponse(**config_data)
