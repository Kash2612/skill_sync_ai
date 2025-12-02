from __future__ import annotations

import json
from typing import Optional
import asyncio

from .base import LLMProvider


class GeminiProvider(LLMProvider):
	def __init__(self, api_key: str, model_id: str = "gemini-2.0-flash") -> None:
		self.name = "gemini"
		self.model_id = model_id
		self._api_key = api_key
		self._client = None
		try:
			import google.generativeai as genai  # type: ignore
			genai.configure(api_key=api_key)
			self._client = genai.GenerativeModel(model_id)
		except Exception:
			self._client = None

	async def generate(
		self,
		prompt: str,
		system_prompt: Optional[str] = None,
		temperature: float = 0.2,
		max_tokens: int = 800,
	) -> str:
		if not self._client:
			# Fallback empty JSON to keep pipeline functional
			return '{"solution":{"text":"No relevant results found. Try rephrasing or adding details."},"confluence":[],"jira":[],"experts":[],"citations":[]}'

		def _run_sync() -> str:
			try:
				# The google-generativeai client is sync; run it in a thread
				import google.generativeai as genai  # type: ignore
				model = self._client
				if system_prompt:
					model = genai.GenerativeModel(self.model_id, system_instruction=system_prompt)
				response = model.generate_content(
					prompt,
					generation_config={
						"temperature": temperature,
						"max_output_tokens": max_tokens,
						"response_mime_type": "application/json",
					},
				)
				text = response.text or ""
				# If it's not valid JSON, try to locate a JSON object
				try:
					json.loads(text)
					return text
				except Exception:
					# Simple heuristic: extract first {...} block
					start = text.find("{")
					end = text.rfind("}")
					if start != -1 and end != -1 and end > start:
						return text[start : end + 1]
					return text
			except Exception:
				return '{"solution":{"text":"No relevant results found. Try rephrasing or adding details."},"confluence":[],"jira":[],"experts":[],"citations":[]}'

		return await asyncio.to_thread(_run_sync)


