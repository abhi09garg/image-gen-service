# Use a PyTorch image with CUDA runtime for GPU workloads.
# You may change to a CPU image or different pytorch tag if desired.
FROM pytorch/pytorch:2.3.1-cuda12.1-cudnn8-runtime

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends git libgl1 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY worker.py /app/worker.py
ENV PYTHONUNBUFFERED=1

CMD ["python", "/app/worker.py"]
