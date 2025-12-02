from __future__ import annotations

import asyncio
import json
from typing import Dict, Any, List, Tuple

from ..config import get_settings, Settings
from ..models.schemas import (
	SearchRequest,
	SearchResult,
	Solution,
	ConfluenceItem,
	JiraItem,
	Expert,
	Citation,
	DebugInfo,
)
from .llm.base import LLMProvider, DummyProvider
from .llm.gemini import GeminiProvider
from .ranking import dedupe_links, rank_confluence, rank_jira, pick_top_experts
from ..connectors import confluence as confluence_connector
from ..connectors import jira as jira_connector
from ..connectors import slack as slack_connector
from ..connectors import github as github_connector
from ..connectors import web_search as web_connector


ALL_SOURCES = ["slack", "confluence", "jira", "github", "web"]


def create_llm_provider(settings: Settings) -> LLMProvider:
	if settings.llm_provider == "gemini" and settings.gemini_api_key:
		return GeminiProvider(api_key=settings.gemini_api_key, model_id=settings.gemini_model_id)
	return DummyProvider()


def build_system_prompt() -> str:
	return (
		'You are an enterprise search answer composer. Given: a user query and aggregated snippets from Slack, '
		'Confluence, Jira, GitHub, and Web. Produce STRICT JSON in the following schema ONLY. Do not include markdown. '
		'Do not hallucinate. Cite items only if present. '
		'Schema: { "solution": { "text": string }, '
		'"confluence": [{"title": string, "url": string, "snippet"?: string, "updatedAt"?: string}], '
		'"jira": [{"key": string, "title": string, "status"?: string, "assignee"?: string, "url": string, "updatedAt"?: string}], '
		'"experts": [{"name": string, "handle"?: string, "email"?: string, "reason": string, "confidence": number}], '
		'"citations": [{"source": string, "url"?: string, "meta"?: object}] }'
	)


def build_user_prompt(query: str, snippets: Dict[str, List[Dict[str, Any]]]) -> str:
	lines: List[str] = []
	lines.append(f"User query:\n{query}\n")
	for source, items in snippets.items():
		lines.append(f"Source: {source}")
		for idx, it in enumerate(items[:5], start=1):
			title = it.get("title") or it.get("key") or it.get("url", "")
			url = it.get("url", "")
			author = it.get("author") or it.get("assignee") or it.get("creator") or ""
			snippet = it.get("snippet") or it.get("text") or it.get("body") or ""
			lines.append(f"- {idx}. title: {title}")
			if author:
				lines.append(f"  author: {author}")
			if url:
				lines.append(f"  url: {url}")
			if snippet:
				lines.append(f"  snippet: {snippet[:500]}")
		lines.append("")
	lines.append(
		"Compose: "
		"1) a concise solution paragraph (1–2 paragraphs); "
		"2) 3–7 confluence links; "
		"3) 3–7 jira tickets; "
		"4) top 3 experts with reasons and confidence (0–1). "
		"Return STRICT JSON only."
	)
	return "\n".join(lines)


async def search_and_compose(payload: SearchRequest) -> SearchResult:
	settings = get_settings()
	llm = create_llm_provider(settings)
	requested_sources = payload.filters.sources if payload.filters and payload.filters.sources else ALL_SOURCES
	requested_sources = [s for s in requested_sources if s in ALL_SOURCES]
	if not requested_sources:
		requested_sources = ALL_SOURCES

	# extract simple keywords for ranking/queries
	import re
	words = re.findall(r"[A-Za-z0-9_\\-]{3,}", payload.query.lower())
	stop = {"what","which","where","when","why","how","issue","issues","facing","having","with","the","and","for","from","into","your","mine","local","machine","run","running","runing"}
	keywords = [w for w in words if w not in stop][:5]

	# Fan-out concurrently (soft timeouts handled by http clients and providers)
	tasks: List[Tuple[str, asyncio.Task]] = []
	if "slack" in requested_sources:
		tasks.append(("slack", asyncio.create_task(slack_connector.search(payload.query, settings))))
	if "confluence" in requested_sources:
		tasks.append(("confluence", asyncio.create_task(confluence_connector.search(payload.query, settings))))
	if "jira" in requested_sources:
		tasks.append(("jira", asyncio.create_task(jira_connector.search(payload.query, settings))))
	if "github" in requested_sources:
		tasks.append(("github", asyncio.create_task(github_connector.search(payload.query, settings))))
	if "web" in requested_sources:
		tasks.append(("web", asyncio.create_task(web_connector.search(payload.query, settings))))

	results_map: Dict[str, Any] = {k: [] for k, _ in tasks}
	if tasks:
		done, _ = await asyncio.wait([t for _, t in tasks], return_when=asyncio.ALL_COMPLETED)
		for source, task in tasks:
			try:
				results_map[source] = task.result()
			except Exception:
				results_map[source] = []

	# Normalize to schema-friendly lists
	confluence_items: List[ConfluenceItem] = []
	for it in results_map.get("confluence", []):
		try:
			confluence_items.append(ConfluenceItem(**it) if isinstance(it, dict) else it)
		except Exception:
			continue
	confluence_items = [ConfluenceItem(**d) if isinstance(d, dict) else d for d in dedupe_links([i.model_dump() for i in confluence_items])]
	confluence_items = rank_confluence(confluence_items, tokens=keywords)

	jira_items: List[JiraItem] = []
	for it in results_map.get("jira", []):
		try:
			jira_items.append(JiraItem(**it) if isinstance(it, dict) else it)
		except Exception:
			continue
	jira_items = [JiraItem(**d) if isinstance(d, dict) else d for d in dedupe_links([i.model_dump() for i in jira_items], key="url")]
	jira_items = rank_jira(jira_items, tokens=keywords)

	# Expert heuristic placeholder
	expert_candidates: List[Tuple[str, str, str, float]] = []
	for ji in jira_items:
		if ji.assignee:
			expert_candidates.append((ji.assignee, ji.assignee, f"Assignee on {ji.key}", 0.7))
	# From GitHub authors
	for gh in results_map.get("github", [])[:10]:
		try:
			author = (gh.get("author") or "").strip()
			if author:
				expert_candidates.append((author, f"@{author}", "Authored relevant GitHub issue/PR", 0.6))
		except Exception:
			continue
	# From Confluence last updated by
	for ci in confluence_items[:10]:
		if ci.author:
			expert_candidates.append((ci.author, ci.author, f"Last updated author on Confluence: {ci.title}", 0.5))
	experts: List[Expert] = pick_top_experts(expert_candidates, top_k=3)

	# Citations (basic)
	citations: List[Citation] = []
	for ci in confluence_items:
		citations.append(Citation(source="confluence", url=ci.url))
	for ji in jira_items:
		citations.append(Citation(source="jira", url=ji.url))
	for gh in results_map.get("github", [])[:10]:
		try:
			if gh.get("url"):
				citations.append(Citation(source="github", url=gh.get("url")))
		except Exception:
			continue

	# LLM composition
	snippets_for_llm: Dict[str, List[Dict[str, Any]]] = {
		"confluence": [ci.model_dump() for ci in confluence_items[:5]],
		"jira": [ji.model_dump() for ji in jira_items[:5]],
		# slack/github/web left as raw dicts (currently empty stubs)
		"slack": results_map.get("slack", [])[:5],
		"github": results_map.get("github", [])[:5],
		"web": results_map.get("web", [])[:5],
	}
	system_prompt = build_system_prompt()
	user_prompt = build_user_prompt(payload.query, snippets_for_llm)

	llm_text = await llm.generate(prompt=user_prompt, system_prompt=system_prompt, temperature=0.2, max_tokens=800)

	parsed: Dict[str, Any] | None = None
	try:
		parsed = json.loads(llm_text)
	except Exception:
		# Retry once with stricter instruction if provider isn't Dummy
		if not isinstance(llm, DummyProvider):
			retry_text = await llm.generate(
				prompt=user_prompt + "\nReturn valid JSON only. Do not include markdown.",
				system_prompt=system_prompt,
				temperature=0.1,
				max_tokens=800,
			)
			try:
				parsed = json.loads(retry_text)
			except Exception:
				parsed = None

	# Heuristic fallback when LLM is unavailable or returns invalid JSON:
	def _compose_fallback_solution() -> str:
		lines: list[str] = []
		lines.append("Here’s a quick path based on what I found:")
		if confluence_items:
			top_conf = ", ".join(ci.title for ci in confluence_items[:3])
			lines.append(f"- Review Confluence: {top_conf}.")
		if jira_items:
			top_jira = ", ".join(f"{ji.key} ({ji.title})" for ji in jira_items[:3])
			lines.append(f"- Check Jira: {top_jira}.")
		if experts:
			top_people = ", ".join(ex.name for ex in experts[:3])
			lines.append(f"- Reach out: {top_people}.")
		if not (confluence_items or jira_items or experts):
			lines.append("No relevant results found. Try rephrasing or adding details.")
		return " ".join(lines)

	if not parsed or not isinstance(parsed, dict):
		parsed = {"solution": {"text": _compose_fallback_solution()}, "confluence": [], "jira": [], "experts": [], "citations": []}

	# Merge LLM output with our ranked items if LLM omitted them
	final_confluence = parsed.get("confluence") or [ci.model_dump() for ci in confluence_items[:7]]
	# Ensure we return top 3 Jira tickets for clarity
	final_jira = parsed.get("jira") or [ji.model_dump() for ji in jira_items[:3]]
	final_experts = parsed.get("experts") or [ex.model_dump() for ex in experts]
	final_citations = parsed.get("citations") or [c.model_dump() for c in citations]

	# Prefer LLM solution, but upgrade if it's generic and we have concrete items
	_solution_text = (parsed.get("solution", {}) or {}).get("text", "").strip() if isinstance(parsed, dict) else ""
	if (not _solution_text or _solution_text.lower().startswith("no relevant result")) and (confluence_items or jira_items or experts):
		_solution_text = _compose_fallback_solution()
	if not _solution_text:
		_solution_text = _compose_fallback_solution()

	result = SearchResult(
		solution=Solution(text=_solution_text),
		confluence=[ConfluenceItem(**it) if isinstance(it, dict) else it for it in final_confluence],
		jira=[JiraItem(**it) if isinstance(it, dict) else it for it in final_jira],
		experts=[Expert(**it) if isinstance(it, dict) else it for it in final_experts],
		citations=[Citation(**it) if isinstance(it, dict) else it for it in final_citations],
		debug=DebugInfo(usedSources=[k for k in requested_sources]),
	)
	return result


