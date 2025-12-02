from __future__ import annotations

from typing import Any, Dict, List
from ..config import Settings


async def search(query: str, settings: Settings) -> List[Dict[str, Any]]:
	if settings.web_search_provider == "tavily" and settings.tavily_api_key:
		# TODO: Implement Tavily search and return normalized dicts
		return []
	# No provider configured
	return []


