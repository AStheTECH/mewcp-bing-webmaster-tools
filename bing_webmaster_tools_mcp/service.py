"""Upstream API client for MewCP Bing Webmaster Tools MCP Server."""

import logging
from typing import Any

import requests
from fastmcp_credentials import get_credentials

from .config import BING_WEBMASTER_API_BASE, CONNECT_TIMEOUT, READ_TIMEOUT

logger = logging.getLogger("bing-webmaster-tools-mcp.service")


def _get_credential() -> str:
    cred = get_credentials()
    if not cred.access_token:
        raise ValueError("No OAuth access token available in credentials")
    return cred.access_token


def _auth_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {_get_credential()}",
        "Content-Type": "application/json; charset=utf-8",
    }


def _parse_retry_after(header: str | None) -> int | None:
    if not header:
        return None
    try:
        return int(header)
    except ValueError:
        return None


def _strip_type_hints(value: Any) -> Any:
    """Recursively drop the `__type` .NET type-hint keys Bing adds to every object."""
    if isinstance(value, dict):
        return {k: _strip_type_hints(v) for k, v in value.items() if k != "__type"}
    if isinstance(value, list):
        return [_strip_type_hints(v) for v in value]
    return value


def api_request(
    method: str,
    endpoint: str,
    body: dict[str, Any] | None = None,
    params: dict[str, Any] | None = None,
    timeout: tuple[int, int] | None = None,
) -> tuple[Any, int, int | None]:
    """Call one Bing Webmaster API method and return `(data, status, retry_after)`.

    `endpoint` is `/{MethodName}` (e.g. `/GetUserSites`). Read methods are `GET` with
    `params` in the query string; write methods are `POST` with a JSON `body`.

    On a 2xx response Bing wraps the result as `{"d": <result>}`. This function unwraps it,
    so `data` is the inner result itself — a dict, a list, a scalar, or `None` for void
    methods (`{"d": null}`). `__type` keys are stripped from every nested object.

    On a non-2xx response `data` is the raw error body, normally
    `{"ErrorCode": <int>, "Message": "<name>"}` (Bing returns errors as HTTP 400), or
    `{"error": "<text>"}` if the body is not JSON.

    Raises `ValueError` / `fastmcp_credentials.CredentialError` when no access token is
    available, and `requests.RequestException` subclasses on transport failure; tools pass
    both to `_handle_request_exc`.
    """
    if timeout is None:
        timeout = (CONNECT_TIMEOUT, READ_TIMEOUT)
    url = f"{BING_WEBMASTER_API_BASE}{endpoint}"
    resp = requests.request(method=method, url=url, headers=_auth_headers(),
                            json=body, params=params, timeout=timeout)
    retry_after = _parse_retry_after(resp.headers.get("Retry-After"))
    try:
        data = resp.json()
    except Exception:
        if 200 <= resp.status_code < 300 and not resp.content:
            return None, resp.status_code, retry_after
        data = {"error": resp.text or "Empty response body"}
    if 200 <= resp.status_code < 300 and isinstance(data, dict) and "d" in data:
        data = data["d"]
    return _strip_type_hints(data), resp.status_code, retry_after
