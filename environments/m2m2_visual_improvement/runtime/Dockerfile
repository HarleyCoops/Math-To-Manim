FROM python:3.12-slim@sha256:6b200f14e577e2a0267f0009c8a50e0e0f3d7f2a0f258f1c7e7c0a4a3f5d8b1a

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

COPY requirements.lock /tmp/requirements.lock
RUN pip install --no-cache-dir -r /tmp/requirements.lock && rm -f /tmp/requirements.lock

RUN useradd --create-home --shell /bin/bash renderer \
    && mkdir -p /workspace/input /workspace/output \
    && chown -R renderer:renderer /workspace

COPY smoke.py /opt/m2m2/smoke.py
USER renderer
WORKDIR /workspace/output

CMD ["python", "/opt/m2m2/smoke.py"]
