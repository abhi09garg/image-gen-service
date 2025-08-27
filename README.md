# GenAI Image Tool (FastAPI + Worker)

## What you get
- FastAPI API at `http://localhost:8000`
- Worker that generates images (Diffusers) and saves to `./data/outputs`
- Redis queue for jobs

## Quick start (recommended: Docker + GPU)

1. Copy `.env.example` to `.env` and edit `MODEL_ID` / `TORCH_DEVICE` if needed.
2. Create directories:
   ```bash
   mkdir -p data/outputs data/tmp
🖼️ GenAI Image Tool

A production-ready AI-powered image generation tool built with FastAPI, Redis, Docker, and Stable Diffusion.
The system consists of a backend API, a worker service for running AI models, and a Redis-based job queue to decouple request handling from image generation.

🚀 Features

🔧 FastAPI Backend – REST API for job submission and status checking.

🧵 Worker Service – Processes image generation jobs asynchronously.

🗂️ Redis Queue – Manages job queuing and status persistence.

📦 Dockerized Setup – Easy to deploy anywhere with docker compose.

🖌️ Stable Diffusion XL – Generates high-quality AI images.

🛠️ Tech Stack

Python 3.10+

FastAPI – Backend framework

Redis – Queue and job store

Uvicorn + Gunicorn – Production-ready ASGI server

Hugging Face Diffusers – Stable Diffusion model pipeline

Docker + Docker Compose – Container orchestration

📂 Project Structure