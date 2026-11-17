# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

FROM python:3.11-slim

WORKDIR /app

RUN useradd --create-home --shell /bin/bash appuser

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser backend/ ./backend/
COPY --chown=appuser:appuser frontend/ ./frontend/
COPY --chown=appuser:appuser third_party/material-symbols/ ./third_party/material-symbols/

USER appuser

EXPOSE 8000

# Configure the model endpoint at runtime, for example:
#   -e OPENAI_BASE_URL=... -e OPENAI_API_KEY=... -e OPENAI_MODEL=...
ENV ENABLE_TRACE_LOGGING="false"

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
