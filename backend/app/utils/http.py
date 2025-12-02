from __future__ import annotations

import httpx
from typing import Optional


def get_async_client(timeout_ms: int) -> httpx.AsyncClient:
	timeout = httpx.Timeout(timeout=(timeout_ms / 1000))
	return httpx.AsyncClient(timeout=timeout, follow_redirects=True)


_shared_client: Optional[httpx.AsyncClient] = None


def shared_async_client(timeout_ms: int) -> httpx.AsyncClient:
	global _shared_client
	if _shared_client is None or _shared_client.is_closed:
		_shared_client = get_async_client(timeout_ms)
	return _shared_client


