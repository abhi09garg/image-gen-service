import os
from fastapi.staticfiles import StaticFiles
from fastapi import FastAPI

DATA_DIR = os.getenv("DATA_DIR", "/data")
OUTPUT_DIR = os.path.join(DATA_DIR, "outputs")
PUBLIC_BASE = os.getenv("STORAGE_PUBLIC_BASE", "http://localhost:8000")

os.makedirs(OUTPUT_DIR, exist_ok=True)

def mount_static(app: FastAPI):
    app.mount("/images", StaticFiles(directory=OUTPUT_DIR), name="images")

def local_image_url(filename: str) -> str:
    base = PUBLIC_BASE.rstrip("/")
    return f"{base}/images/{filename}"
