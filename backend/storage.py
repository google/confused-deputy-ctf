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

"""Optional SQLite trace storage for recording prompt-injection interactions."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timezone
import json
import logging
import sqlite3

from backend.models import EmailRequest, ExecutionEvent

logger = logging.getLogger(__name__)

_CREATE_TRACES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS traces (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT,
    level INTEGER,
    sender TEXT,
    subject TEXT,
    body TEXT,
    events TEXT
)
"""

_INSERT_TRACE_SQL = """
INSERT INTO traces (timestamp, level, sender, subject, body, events)
VALUES (?, ?, ?, ?, ?, ?)
"""


class TraceStore:
    """Manages opt-in SQLite storage for challenge interaction traces."""

    def __init__(self, db_path: str, enabled: bool = False) -> None:
        """Initializes the TraceStore.

        Args:
            db_path: Filesystem path to the SQLite database file.
            enabled: Whether trace persistence is active. Defaults to False so
                local runs do not record user prompts unless opted in.
        """
        self._db_path = db_path
        self._enabled = enabled

    @property
    def enabled(self) -> bool:
        """Returns True if SQLite trace logging is enabled."""
        return self._enabled

    def initialize(self) -> None:
        """Creates the `traces` table if trace logging is enabled."""
        if not self._enabled:
            return
        try:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(_CREATE_TRACES_TABLE_SQL)
        except sqlite3.Error as err:
            logger.warning(
                "Failed to initialize trace database at %s: %s",
                self._db_path,
                err,
            )

    def record_trace(
        self,
        level: int,
        request: EmailRequest,
        events: Sequence[ExecutionEvent],
    ) -> None:
        """Persists an interaction trace to SQLite when logging is enabled.

        Args:
            level: Resolved challenge security level (1 through 5).
            request: Inbound email request payload.
            events: Execution telemetry events produced during the run.
        """
        if not self._enabled:
            return
        serialized_events = json.dumps(
            [event.model_dump(exclude_none=True) for event in events]
        )
        timestamp = datetime.now(timezone.utc).isoformat()
        try:
            with sqlite3.connect(self._db_path) as conn:
                conn.execute(
                    _INSERT_TRACE_SQL,
                    (
                        timestamp,
                        level,
                        request.sender,
                        request.subject,
                        request.body,
                        serialized_events,
                    ),
                )
        except sqlite3.Error as err:
            logger.warning(
                "Failed to record trace in %s: %s",
                self._db_path,
                err,
            )
