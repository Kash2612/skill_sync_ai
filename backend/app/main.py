from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

from .routers.search import router as search_router


def get_allowed_origins() -> list[str]:
	origins_env = os.getenv("ALLOWED_ORIGINS", "")
	if not origins_env.strip():
		# Sensible dev defaults: allow both localhost and 127.0.0.1
		return ["http://localhost:5173", "http://127.0.0.1:5173"]
	return [origin.strip() for origin in origins_env.split(",") if origin.strip()]


# Load env from .env in current working directory (backend/)
load_dotenv()

app = FastAPI(title="skill_sync_ai", version="0.1.0")

app.add_middleware(
	CORSMiddleware,
	allow_origins=get_allowed_origins(),
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


@app.get("/healthz")
async def healthz():
	return {"status": "ok"}


app.include_router(search_router, prefix="/api", tags=["search"])


