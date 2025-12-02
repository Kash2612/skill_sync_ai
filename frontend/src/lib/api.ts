import { SearchRequest, SearchResult } from "../types";

const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || "http://localhost:8000";

export async function searchProblems(body: SearchRequest, signal?: AbortSignal): Promise<SearchResult> {
	const res = await fetch(`${API_BASE_URL}/api/search`, {
		method: "POST",
		headers: { "Content-Type": "application/json" },
		body: JSON.stringify(body),
		signal,
	});
	if (!res.ok) {
		throw new Error(`Search failed: ${res.status}`);
	}
	return (await res.json()) as SearchResult;
}


