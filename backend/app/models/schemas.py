from __future__ import annotations

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class Filters(BaseModel):
	sources: Optional[List[str]] = Field(default=None, description='Allowed: ["slack","confluence","jira","github","web"]')


class SearchRequest(BaseModel):
	query: str
	filters: Optional[Filters] = None


class Solution(BaseModel):
	text: str


class ConfluenceItem(BaseModel):
	title: str
	url: str
	snippet: Optional[str] = None
	updatedAt: Optional[str] = None
	author: Optional[str] = None


class JiraItem(BaseModel):
	key: str
	title: str
	status: Optional[str] = None
	assignee: Optional[str] = None
	url: str
	updatedAt: Optional[str] = None


class Expert(BaseModel):
	name: str
	handle: Optional[str] = None
	email: Optional[str] = None
	reason: str
	confidence: float


class Citation(BaseModel):
	source: str
	url: Optional[str] = None
	meta: Optional[Dict[str, Any]] = None


class DebugInfo(BaseModel):
	timingsMs: Optional[Dict[str, int]] = None
	usedSources: List[str] = []


class SearchResult(BaseModel):
	solution: Solution
	confluence: List[ConfluenceItem] = []
	jira: List[JiraItem] = []
	experts: List[Expert] = []
	citations: List[Citation] = []
	debug: Optional[DebugInfo] = None


