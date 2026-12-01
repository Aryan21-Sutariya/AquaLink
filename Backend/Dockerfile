FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install CPU-only PyTorch and torchvision first to avoid CUDA wheels
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu \
    torch==2.11.0 torchvision==0.26.0

# Install remaining backend dependencies preserving exact versions
COPY Backend/requirements.txt /app/Backend/requirements.txt
RUN pip install --no-cache-dir -r /app/Backend/requirements.txt

# Pre-cache DINOv2 model and weights during image build
RUN python -c "import torch; torch.hub.load('facebookresearch/dinov2', 'dinov2_vits14')"

# Copy backend source explicitly (excludes .env, venv, and __pycache__)
COPY Backend/main.py /app/Backend/main.py
COPY Backend/alembic.ini /app/Backend/alembic.ini
COPY Backend/alembic /app/Backend/alembic
COPY Backend/auth /app/Backend/auth
COPY Backend/config /app/Backend/config
COPY Backend/data_ingestion /app/Backend/data_ingestion
COPY Backend/database /app/Backend/database
COPY Backend/datasetSearch /app/Backend/datasetSearch
COPY Backend/ml_models /app/Backend/ml_models
COPY Backend/routes /app/Backend/routes
COPY Backend/services /app/Backend/services
COPY Backend/speciesId /app/Backend/speciesId

# Copy required model checkpoint and class-names metadata referenced by speciesId/model_loader.py
COPY ml_models/saved/species_cnn.pt /app/ml_models/saved/species_cnn.pt
COPY data/class_names.json /app/data/class_names.json

# Also expose symlinks under /app/Backend/ so both ../../ and ../ relative env paths resolve
RUN mkdir -p /app/Backend/data /app/Backend/ml_models/saved && \
    ln -sf /app/ml_models/saved/species_cnn.pt /app/Backend/ml_models/saved/species_cnn.pt && \
    ln -sf /app/data/class_names.json /app/Backend/data/class_names.json

WORKDIR /app/Backend

EXPOSE 8080

CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]
