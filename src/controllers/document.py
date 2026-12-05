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

from fastapi import UploadFile


async def process_document_upload(file: UploadFile, description: str | None = None) -> dict[str, Any]:
    """Process an uploaded document or file, capturing metadata and validating intake."""
    contents = await file.read()
    size_bytes = len(contents)
    await file.seek(0)

    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": size_bytes,
        "description": description,
        "status": "received",
    }


def process_form_data(title: str, content: str, category: str | None = None) -> dict[str, Any]:
    """Process standard form submissions."""
    return {
        "title": title,
        "content": content,
        "category": category or "general",
        "status": "processed",
    }
