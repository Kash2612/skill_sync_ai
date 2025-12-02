from __future__ import annotations

from typing import List
import re
from ..config import Settings
from ..models.schemas import ConfluenceItem
from ..utils.http import shared_async_client


def _strip_html(value: str) -> str:
	return re.sub(r"<[^>]+>", "", value or "")


def _keywords(query: str, max_terms: int = 5) -> list[str]:
	words = re.findall(r"[A-Za-z0-9_\\-]{3,}", query.lower())
	stop = {"what","which","where","when","why","how","issue","issues","facing","having","with","the","and","for","from","into","your","mine","local","machine","run","running","runing"}
	unique = []
	for w in words:
		if w in stop:
			continue
		if w not in unique:
			unique.append(w)
	return unique[:max_terms]


async def search(query: str, settings: Settings) -> List[ConfluenceItem]:
	if not (settings.atlassian_email and settings.atlassian_api_token and settings.confluence_base_url):
		return []

	base = settings.confluence_base_url.rstrip("/")
	url = f"{base}/rest/api/search"
	client = shared_async_client(settings.request_timeout_ms)

	terms = _keywords(query)
	if terms:
		# Build OR CQL across text and title for better recall
		clauses = [f'text ~ "{t}"' for t in terms] + [f'title ~ "{t}"' for t in terms]
		cql = " OR ".join(clauses)
	else:
		cql = f'text ~ "{query}"'

	params = {"cql": cql, "limit": 20, "expand": "content.version,content.history"}
	try:
		resp = await client.get(
			url,
			params=params,
			auth=(settings.atlassian_email, settings.atlassian_api_token),
			headers={"Accept": "application/json"},
		)
		if resp.status_code != 200:
			return []
		data = resp.json()
	except Exception:
		return []

	items: List[ConfluenceItem] = []
	for r in (data.get("results") or []):
		content = r.get("content") or {}
		title = (r.get("title") or content.get("title") or "").strip() or "Untitled"

		# Build web URL
		webui = (content.get("_links") or {}).get("webui") or ""
		if webui:
			link = f"{base}{webui}"
		else:
			link = (r.get("url") or "").strip()

		excerpt = r.get("excerpt") or ""
		excerpt = _strip_html(excerpt)

		updated = ((content.get("version") or {}).get("when") or "").strip()
		author = ""
		try:
			hist = (content.get("history") or {})
			author = ((hist.get("lastUpdated") or {}).get("by") or {}).get("displayName") or ""
			if not author:
				author = (hist.get("createdBy") or {}).get("displayName") or ""
		except Exception:
			author = ""

		try:
			items.append(
				ConfluenceItem(
					title=title,
					url=link,
					snippet=excerpt if excerpt else None,
					updatedAt=updated if updated else None,
					author=author or None,
				)
			)
		except Exception:
			continue

	return items


