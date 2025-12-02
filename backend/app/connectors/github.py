from __future__ import annotations

from typing import Any, Dict, List
from ..config import Settings
from ..utils.http import shared_async_client


def _parse_repo_from_api_url(url: str) -> str:
	# Example: https://api.github.com/repos/OWNER/REPO
	try:
		parts = url.strip("/").split("/")
		owner = parts[-2]
		repo = parts[-1]
		return f"{owner}/{repo}"
	except Exception:
		return ""


def _keywords(query: str, max_terms: int = 5) -> list[str]:
	import re
	words = re.findall(r"[A-Za-z0-9_\\-]{3,}", query.lower())
	stop = {"what","which","where","when","why","how","issue","issues","facing","having","with","the","and","for","from","into","your","mine","local","machine","run","running","runing"}
	unique = []
	for w in words:
		if w in stop:
			continue
		if w not in unique:
			unique.append(w)
	return unique[:max_terms]


async def search(query: str, settings: Settings) -> List[Dict[str, Any]]:
	if not settings.github_token:
		return []

	client = shared_async_client(settings.request_timeout_ms)
	api_url = "https://api.github.com/search/issues"
	terms = _keywords(query)
	q_query = " ".join(terms) if terms else query
	params = {
		"q": f'{q_query} in:title,body',
		"sort": "updated",
		"order": "desc",
		"per_page": 20,
	}
	headers = {
		"Accept": "application/vnd.github.text-match+json",
		"Authorization": f"Bearer {settings.github_token}",
		"X-GitHub-Api-Version": "2022-11-28",
		"User-Agent": "skill_sync_ai",
	}
	try:
		resp = await client.get(api_url, params=params, headers=headers)
		if resp.status_code != 200:
			return []
		data = resp.json()
	except Exception:
		return []

	items: List[Dict[str, Any]] = []
	for it in (data.get("items") or []):
		snippet = ""
		text_matches = it.get("text_matches") or []
		if text_matches:
			frag = (text_matches[0] or {}).get("fragment") or ""
			snippet = frag[:500]
		author = ((it.get("user") or {}).get("login") or "").strip()
		repo_api_url = it.get("repository_url") or ""
		repo = _parse_repo_from_api_url(repo_api_url)
		items.append(
			{
				"title": it.get("title") or "",
				"url": it.get("html_url") or "",
				"snippet": snippet or None,
				"author": author or None,
				"repo": repo or None,
				"state": it.get("state") or None,
				"updatedAt": it.get("updated_at") or None,
			}
		)
	return items


