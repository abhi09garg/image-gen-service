import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from .queue import enqueue, set_hash, get_hash
from .storage import mount_static, local_image_url
from .safety import prompt_allowed
from .utils import new_id, now_ts

app = FastAPI(title="GenAI Image API", version="0.1.0")

# --- CORS ---
origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins if origins else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Static images ---
mount_static(app)


class JobCreate(BaseModel):
    prompt: str = Field(..., min_length=3, max_length=2000)
    mode: str = Field("txt2img")
    params: dict = {}
    webhook_url: str | None = None
    user_id: str | None = None


@app.get("/v1/health")
def health():
    return {"ok": True}


@app.post("/v1/jobs")
def create_job(j: JobCreate):
    if not prompt_allowed(j.prompt):
        raise HTTPException(400, "Prompt rejected by safety filter")

    job_id = new_id()
    job = {
        "id": job_id,
        "status": "queued",
        "created_at": now_ts(),
        "prompt": j.prompt,
        "mode": j.mode,
        "params": j.params,
        "user_id": j.user_id,
        "webhook_url": j.webhook_url,
    }
    set_hash(f"job:{job_id}", job)
    enqueue(job_id)
    return {"id": job_id, "status": "queued"}


@app.get("/v1/jobs/{job_id}")
def get_job(job_id: str):
    data = get_hash(f"job:{job_id}")
    if not data:
        raise HTTPException(404, "Not found")
    if data.get("result_file") and not data.get("result_url"):
        data["result_url"] = local_image_url(data["result_file"])
    return data
