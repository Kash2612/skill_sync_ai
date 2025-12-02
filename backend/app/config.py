import os
from typing import List


class Settings:
	def __init__(self) -> None:
		self.port: int = int(os.getenv("PORT", "8000"))
		self.allowed_origins: List[str] = [
			o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",") if o.strip()
		]

		# LLM
		self.llm_provider: str = os.getenv("LLM_PROVIDER", "gemini")
		self.gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
		self.gemini_model_id: str = os.getenv("GEMINI_MODEL_ID", "gemini-2.0-flash")

		# Slack
		self.slack_bot_token: str = os.getenv("SLACK_BOT_TOKEN", "")

		# Atlassian (Confluence / Jira)
		self.atlassian_email: str = os.getenv("ATLASSIAN_EMAIL", "")
		self.atlassian_api_token: str = os.getenv("ATLASSIAN_API_TOKEN", "")
		self.confluence_base_url: str = os.getenv("ATLASSIAN_CONFLUENCE_BASE_URL", "")
		self.jira_base_url: str = os.getenv("ATLASSIAN_JIRA_BASE_URL", "")
		jira_projects_env = os.getenv("JIRA_PROJECTS", "").strip()
		self.jira_projects: List[str] = [p.strip() for p in jira_projects_env.split(",") if p.strip()]

		# GitHub
		self.github_token: str = os.getenv("GITHUB_TOKEN", "")

		# Web search
		self.web_search_provider: str = os.getenv("WEB_SEARCH_PROVIDER", "tavily")
		self.tavily_api_key: str = os.getenv("TAVILY_API_KEY", "")

		# Cache / Redis (not used in MVP)
		self.enable_redis: bool = os.getenv("ENABLE_REDIS", "false").lower() == "true"
		self.redis_url: str = os.getenv("REDIS_URL", "redis://localhost:6379")

		# Timeouts
		self.request_timeout_ms: int = int(os.getenv("REQUEST_TIMEOUT_MS", "10000"))
		# Debug
		self.debug_connectors: bool = os.getenv("DEBUG_CONNECTORS", "false").lower() == "true"


_settings: Settings | None = None


def get_settings() -> Settings:
	global _settings
	if _settings is None:
		_settings = Settings()
	return _settings


