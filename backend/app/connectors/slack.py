from __future__ import annotations

from typing import Any, Dict, List
from ..config import Settings


async def search(query: str, settings: Settings) -> List[Dict[str, Any]]:
	# Placeholder: return empty list if no token configured.
	if not settings.slack_bot_token:
		return []
	# TODO: Implement Slack Web API search.messages
	return []


