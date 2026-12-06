FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    libcairo2-dev \
    libpango1.0-dev \
    pkg-config \
    tesseract-ocr \
    tesseract-ocr-eng \
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY hf_manim_openenv ./hf_manim_openenv

RUN pip install --no-cache-dir . manim==0.19.2

EXPOSE 7860
CMD ["uvicorn", "hf_manim_openenv.server:app", "--host", "0.0.0.0", "--port", "7860"]
