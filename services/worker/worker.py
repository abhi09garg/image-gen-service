import os, time, json
from redis import Redis
from PIL import Image
import torch

from diffusers import StableDiffusionXLPipeline, DPMSolverMultistepScheduler

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
r = Redis.from_url(REDIS_URL, decode_responses=True)
QUEUE_KEY = "queue:gen"

DATA_DIR = os.getenv("DATA_DIR", "/data")
OUTPUT_DIR = os.path.join(DATA_DIR, "outputs")
MODEL_ID = os.getenv("MODEL_ID", "stabilityai/stable-diffusion-xl-base-1.0")
TORCH_DEVICE = os.getenv("TORCH_DEVICE", "cuda")
SAFETY_ENABLED = os.getenv("SAFETY_ENABLED", "true").lower() == "true"

os.makedirs(OUTPUT_DIR, exist_ok=True)

_device = "cuda" if (TORCH_DEVICE == "cuda" and torch.cuda.is_available()) else "cpu"
dtype = torch.float16 if _device == "cuda" else torch.float32

print(f"[worker] Starting. Loading model {MODEL_ID} on {_device} (dtype={dtype}) ...")

# Load model once
pipe = StableDiffusionXLPipeline.from_pretrained(
    MODEL_ID,
    torch_dtype=dtype,
    use_safetensors=True,
)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config)
pipe = pipe.to(_device)

if _device == "cuda":
    try:
        pipe.enable_attention_slicing()
    except Exception:
        pass

DEFAULT_NEG = "low quality, blurry, watermark, text, logo"

def update(job_id, **fields):
    encoded = {k: json.dumps(v) if isinstance(v, (dict,list)) else v for k,v in fields.items()}
    r.hset(f"job:{job_id}", mapping=encoded)

def storage_save(img: Image.Image, job_id: str) -> str:
    filename = f"{job_id}.png"
    path = os.path.join(OUTPUT_DIR, filename)
    img.save(path, format="PNG")
    return filename

def generate_image(job: dict):
    params = job.get("params") or {}
    if isinstance(params, str):
        try:
            params = json.loads(params)
        except Exception:
            params = {}

    width = int(params.get("width", 1024))
    height = int(params.get("height", 1024))
    guidance = float(params.get("cfg", 5.0))
    steps = int(params.get("steps", 28))
    negative = params.get("negative_prompt", DEFAULT_NEG)
    seed = int(params.get("seed", torch.seed() % 2**32))
    generator = torch.Generator(device=_device).manual_seed(seed)

    prompt = job.get("prompt", "")
    autocast_device = "cuda" if _device == "cuda" else "cpu"

    with torch.autocast(autocast_device):
        result = pipe(
            prompt=prompt,
            negative_prompt=negative,
            width=width,
            height=height,
            guidance_scale=guidance,
            num_inference_steps=steps,
            generator=generator,
        )
    return result.images[0], seed

def run_once():
    job_id = r.lpop(QUEUE_KEY)
    if not job_id:
        time.sleep(0.25)
        return

    print(f"[worker] picked job {job_id}")
    update(job_id, status="running", started_at=int(time.time()))
    raw = r.hgetall(f"job:{job_id}")
    job = {k: (json.loads(v) if v and v.startswith("{") or v.startswith("[") else v) for k,v in raw.items()}

    try:
        # generate
        img, seed = generate_image(job)
        fname = storage_save(img, job_id)
        update(job_id, status="succeeded", completed_at=int(time.time()), result_file=fname, seed=seed)
        print(f"[worker] job {job_id} succeeded -> {fname}")
    except Exception as e:
        update(job_id, status="failed", error=str(e), completed_at=int(time.time()))
        print(f"[worker] job {job_id} failed: {e}")

if __name__ == "__main__":
    print("[worker] ready and listening for jobs")
    while True:
        run_once()
