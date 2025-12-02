from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional


class LLMProvider(ABC):
	"""Abstract interface for LLM providers."""

	name: str
	model_id: str

	@abstractmethod
	async def generate(
		self,
		prompt: str,
		system_prompt: Optional[str] = None,
		temperature: float = 0.2,
		max_tokens: int = 800,
	) -> str:
		...


class DummyProvider(LLMProvider):
	def __init__(self) -> None:
		self.name = "dummy"
		self.model_id = "none"

	async def generate(self, prompt: str, system_prompt: str | None = None, temperature: float = 0.2, max_tokens: int = 800) -> str:
		# Always return an empty JSON structure compatible with schema fields (caller can patch).
		return '{"solution":{"text":"No relevant results found. Try rephrasing or adding details."},"confluence":[],"jira":[],"experts":[],"citations":[]}'


