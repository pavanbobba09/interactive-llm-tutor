import os
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import httpx

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPSTREAM_BASE_URL = os.getenv("UPSTREAM_BASE_URL", "https://api.openai.com")
UPSTREAM_API_KEY = os.getenv("UPSTREAM_API_KEY", "")

# serve built React
app.mount("/", StaticFiles(directory="frontend/build", html=True), name="static")

async def proxy_post(path: str, body: dict, headers: dict):
    url = f"{UPSTREAM_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    req_headers = {"Content-Type": "application/json"}
    if UPSTREAM_API_KEY:
        req_headers["Authorization"] = f"Bearer {UPSTREAM_API_KEY}"
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(url, json=body, headers=req_headers)
        return Response(content=r.content, status_code=r.status_code, media_type="application/json")

@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    body = await request.json()
    return await proxy_post("/v1/chat/completions", body, dict(request.headers))
