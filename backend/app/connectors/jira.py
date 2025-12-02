from __future__ import annotations

from typing import List
import re
from ..config import Settings
from ..models.schemas import JiraItem
from ..utils.http import shared_async_client
from ..utils.logging import get_logger

logger = get_logger(__name__)


def _browse_url(base: str, key: str) -> str:
	base = base.rstrip("/")
	return f"{base}/browse/{key}"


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


async def search(query: str, settings: Settings) -> List[JiraItem]:
	if not (settings.atlassian_email and settings.atlassian_api_token and settings.jira_base_url):
		return []

	base = settings.jira_base_url.rstrip("/")
	url_search = f"{base}/rest/api/3/search"
	url_search_jql = f"{base}/rest/api/3/search/jql"
	client = shared_async_client(settings.request_timeout_ms)

	terms = _keywords(query)
	project_clause = ""
	if getattr(settings, "jira_projects", None):
		project_list = ",".join([p for p in settings.jira_projects])
		project_clause = f"project in ({project_list})"

	where = ""
	if terms:
		# include comment field and wildcards
		clauses = []
		for t in terms:
			clauses.extend([
				f'summary ~ "{t}*"',
				f'description ~ "{t}*"',
				f'comment ~ "{t}*"'
			])
		where = " OR ".join(clauses)
	else:
		where = f'text ~ "{query}"'

	if project_clause:
		jql = f"({project_clause}) AND ({where}) ORDER BY updated DESC"
	else:
		jql = f"{where} ORDER BY updated DESC"
	if getattr(settings, "debug_connectors", False):
		logger.info("JIRA query JQL: %s", jql)
	# Prefer new API (GET /search/jql?jql=...). If not available, fallback to legacy GET /search.
	data = None
	try:
		resp = await client.get(
			url_search_jql,
			params={
				"jql": jql,
				"maxResults": 50,
				"fields": "summary,status,assignee,updated",
			},
			auth=(settings.atlassian_email, settings.atlassian_api_token),
			headers={"Accept": "application/json"},
		)
		if getattr(settings, "debug_connectors", False):
			logger.info("JIRA GET /search/jql status=%s", resp.status_code)
		if resp.status_code == 200:
			data = resp.json()
		else:
			# Fallback to legacy GET /search (some instances may still allow it)
			resp2 = await client.get(
				url_search,
				params={
					"jql": jql,
					"maxResults": 50,
					"fields": "summary,status,assignee,updated",
				},
				auth=(settings.atlassian_email, settings.atlassian_api_token),
				headers={"Accept": "application/json"},
			)
			if getattr(settings, "debug_connectors", False):
				logger.info("JIRA GET /search status=%s", resp2.status_code)
			if resp2.status_code != 200:
				if getattr(settings, "debug_connectors", False):
					try:
						logger.info("JIRA error body: %s", resp2.text[:500])
					except Exception:
						pass
				return []
			data = resp2.json()
	except Exception:
		return []

	issues = data.get("issues") or []
	# Fallback pass: try wildcard and known synonyms if zero results
	if not issues and terms:
		aliases = set(terms)
		# Simple alias mapping
		if "docutron" in aliases:
			aliases.update(["auto-ddi", "docprobe", "docutron*"])
		wild = " OR ".join([f'summary ~ "{t}*" OR description ~ "{t}*"' if not t.endswith("*") else f'summary ~ "{t}" OR description ~ "{t}"' for t in aliases])
		fallback_jql = f"{wild} ORDER BY updated DESC"
		try:
			resp2 = await client.get(
				url,
				params={"jql": fallback_jql, "maxResults": 20, "fields": "summary,status,assignee,updated"},
				auth=(settings.atlassian_email, settings.atlassian_api_token),
				headers={"Accept": "application/json"},
			)
			if resp2.status_code == 200:
				data = resp2.json()
				issues = data.get("issues") or []
		except Exception:
			pass

	items: List[JiraItem] = []
	for issue in issues:
		key = issue.get("key") or ""
		fields = issue.get("fields") or {}
		title = (fields.get("summary") or "").strip() or key or "Untitled"
		status = ((fields.get("status") or {}).get("name") or "").strip()
		assignee = ((fields.get("assignee") or {}).get("displayName") or "").strip()
		updated = (fields.get("updated") or "").strip()
		link = _browse_url(settings.jira_base_url, key) if key else ""
		try:
			items.append(
				JiraItem(
					key=key,
					title=title,
					status=status or None,
					assignee=assignee or None,
					url=link,
					updatedAt=updated or None,
				)
			)
		except Exception:
			continue

	return items


