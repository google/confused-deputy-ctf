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

"""Short, player-facing descriptions of failed model API calls."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from openai import APIConnectionError, APIStatusError, APITimeoutError

_RESEND_HINT = "Please resend your email."


def _provider_error(body: object) -> Mapping[str, Any] | None:
    """Returns the provider's error object from an error response body.

    Handles the OpenAI format ({"error": {...}}, which the SDK may already
    unwrap) and the list-wrapped format ([{"error": {...}}]) returned by some
    OpenAI-compatible endpoints.
    """
    if isinstance(body, list) and body:
        body = body[0]
    if not isinstance(body, Mapping):
        return None
    error = body.get("error", body)
    return error if isinstance(error, Mapping) else None


def describe_llm_error(err: Exception) -> str:
    """Explains a failed model API call in one line for the execution log.

    The OpenAI SDK only adds the provider's message to the exception text when
    the error body is a JSON object, so list-wrapped errors show up as just
    "Error code: 500". This reads the provider
    error itself and says whether resending the email is likely to help. By
    the time an exception gets here, the SDK has already retried rate limits,
    server errors, timeouts and connection errors (see OPENAI_MAX_RETRIES).

    Args:
        err: Exception raised while calling the model.

    Returns:
        A short description of the failure.
    """
    if isinstance(err, APITimeoutError):
        return (
            "The model provider did not respond in time "
            f"(OPENAI_TIMEOUT_SECONDS). {_RESEND_HINT}"
        )
    if isinstance(err, APIConnectionError):
        return (
            "Could not connect to the model provider. Check that the "
            "server's OPENAI_BASE_URL is reachable."
        )
    if not isinstance(err, APIStatusError):
        return str(err) or type(err).__name__

    error = _provider_error(err.body) or {}
    label = f"HTTP {err.status_code}"
    status = error.get("status")
    if isinstance(status, str) and status:
        label += f" {status}"

    if "overload" in str(err.body).lower():
        return (
            f"The model provider is overloaded ({label}). This is not caused "
            "by your email. Please resend it in a few seconds."
        )

    message = error.get("message")
    if isinstance(message, str) and message.strip():
        label += f": {message.strip().rstrip('.')}"
    if err.status_code == 429:
        return (
            f"The model provider's rate limit or quota was reached ({label}). "
            "Wait a moment, then resend your email."
        )
    if err.status_code >= 500:
        return (
            f"The model provider had a temporary error ({label}). "
            f"{_RESEND_HINT}"
        )
    return f"The model provider rejected the request ({label})."
