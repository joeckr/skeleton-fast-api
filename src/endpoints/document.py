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

from typing import Any

from fastapi import APIRouter, File, Form, UploadFile

from controllers.document import (  # pyrefly: ignore [missing-import]
    process_document_upload,
    process_form_data,
)

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(..., description="Document or media file to upload"),
    description: str | None = Form(None, description="Optional document description"),
) -> dict[str, Any]:
    """Ingest documents and file attachments via multipart/form-data."""
    result = await process_document_upload(file=file, description=description)
    return {
        "status": "ok",
        "document": result,
    }


@router.post("/form")
def submit_form(
    title: str = Form(..., description="Form entry title"),
    content: str = Form(..., description="Form body content"),
    category: str | None = Form(None, description="Optional classification category"),
) -> dict[str, Any]:
    """Ingest structured form data via application/x-www-form-urlencoded or multipart/form-data."""
    result = process_form_data(title=title, content=content, category=category)
    return {
        "status": "ok",
        "data": result,
    }
