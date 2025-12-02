from __future__ import annotations

from typing import List, Tuple, Dict, Any
from ..models.schemas import ConfluenceItem, JiraItem, Expert


def dedupe_links(items: List[Dict[str, Any]], key: str = "url") -> List[Dict[str, Any]]:
	seen = set()
	out: List[Dict[str, Any]] = []
	for it in items:
		u = it.get(key)
		if u and u not in seen:
			seen.add(u)
			out.append(it)
	return out


def rank_confluence(items: List[ConfluenceItem], tokens: List[str] | None = None) -> List[ConfluenceItem]:
	if not items:
		return items
	tokens = [t.lower() for t in (tokens or [])]
	def score(item: ConfluenceItem) -> int:
		s = 0
		title = (item.title or "").lower()
		snippet = (item.snippet or "").lower()
		for t in tokens:
			if t and (t in title or t in snippet):
				s += 5
		# small bonus if snippet exists
		if item.snippet:
			s += 1
		return s
	return sorted(items, key=score, reverse=True)


def rank_jira(items: List[JiraItem], tokens: List[str] | None = None) -> List[JiraItem]:
	if not items:
		return items
	tokens = [t.lower() for t in (tokens or [])]
	def score(item: JiraItem) -> int:
		s = 0
		title = (item.title or "").lower()
		for t in tokens:
			if t and t in title:
				s += 5
		# boost if status not Done
		if (item.status or "").lower() not in ("done", "closed", "resolved"):
			s += 1
		return s
	return sorted(items, key=score, reverse=True)


def pick_top_experts(candidates: List[Tuple[str, str, str, float]], top_k: int = 3) -> List[Expert]:
	# candidates: (name, handle_or_email, reason, score)
	candidates = sorted(candidates, key=lambda x: x[3], reverse=True)
	top = []
	seen = set()
	for name, contact, reason, score in candidates:
		if name in seen:
			continue
		seen.add(name)
		handle = contact if contact.startswith("@") else None
		email = contact if "@" in contact and not contact.startswith("@") else None
		top.append(Expert(name=name, handle=handle, email=email, reason=reason, confidence=max(0.0, min(1.0, score))))
		if len(top) >= top_k:
			break
	return top


