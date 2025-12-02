from fastapi import APIRouter
from ..models.schemas import SearchRequest, SearchResult
from ..services.search_orchestrator import search_and_compose


router = APIRouter()


@router.post("/search", response_model=SearchResult)
async def search(payload: SearchRequest) -> SearchResult:
	return await search_and_compose(payload)


