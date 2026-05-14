import re
import time
from typing import Any, Optional

import httpx

_FILTER_RE = re.compile(r"^\[(eq|not_eq|gt|gte|lt|lte|like|not_like|range)\](.+)$")

BASE_URL = "https://api.e-boekhouden.nl"
_TOKEN_BUFFER = 60  # re-auth 60s before expiry


class EBoekhoudenClient:
    def __init__(self, access_token: str, source: str = "MCP") -> None:
        self._access_token = access_token
        self._source = source[:10]
        self._session_token: Optional[str] = None
        self._expires_at: float = 0.0

    def _ensure_auth(self) -> None:
        if self._session_token and time.monotonic() < self._expires_at - _TOKEN_BUFFER:
            return
        r = httpx.post(
            f"{BASE_URL}/v1/session",
            json={"accessToken": self._access_token, "source": self._source},
        )
        _raise(r)
        data = r.json()
        self._session_token = data["token"]
        self._expires_at = time.monotonic() + data["expiresIn"]

    def _headers(self) -> dict[str, str]:
        self._ensure_auth()
        return {"Authorization": f"Bearer {self._session_token}"}

    def get(self, path: str, params: Optional[dict] = None) -> Any:
        p = _expand_filters({k: v for k, v in (params or {}).items() if v is not None})
        r = httpx.get(f"{BASE_URL}{path}", headers=self._headers(), params=p)
        _raise(r)
        return r.json()

    def post(self, path: str, body: Optional[dict] = None) -> Any:
        b = _clean(body or {})
        r = httpx.post(f"{BASE_URL}{path}", headers=self._headers(), json=b)
        _raise(r)
        if r.status_code == 204 or not r.content:
            return None
        return r.json()

    def patch(self, path: str, body: Optional[dict] = None) -> None:
        b = _clean(body or {})
        r = httpx.patch(f"{BASE_URL}{path}", headers=self._headers(), json=b)
        _raise(r)

    def delete(self, path: str) -> None:
        r = httpx.delete(f"{BASE_URL}{path}", headers=self._headers())
        _raise(r)

    def invalidate(self) -> None:
        self._session_token = None
        self._expires_at = 0.0


def _clean(d: dict) -> dict:
    return {k: v for k, v in d.items() if v is not None}


def _expand_filters(params: dict) -> dict:
    """Rewrite filter-operator values into the key format the API expects.

    Input:  {"date": "[gte]2026-01-14"}
    Output: {"date[gte]": "2026-01-14"}

    Plain values (no operator prefix) are passed through unchanged.
    """
    out = {}
    for k, v in params.items():
        if isinstance(v, str):
            m = _FILTER_RE.match(v)
            if m:
                out[f"{k}[{m.group(1)}]"] = m.group(2)
                continue
        out[k] = v
    return out


def _raise(r: httpx.Response) -> None:
    try:
        r.raise_for_status()
    except httpx.HTTPStatusError as exc:
        try:
            detail = r.json()
        except Exception:
            detail = r.text
        raise RuntimeError(f"HTTP {r.status_code}: {detail}") from exc
