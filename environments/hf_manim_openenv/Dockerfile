FROM manimcommunity/manim:v0.19.0

USER root
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    M2M_HF_TRACE_DIR=/tmp/hf_openenv_traces

RUN apt-get update && apt-get install -y --no-install-recommends \
    tesseract-ocr \
    tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY pyproject.toml README.md ./
COPY hf_manim_openenv ./hf_manim_openenv

RUN pip install --no-cache-dir . \
    && mkdir -p /tmp/hf_openenv_traces \
    && chmod -R 777 /tmp/hf_openenv_traces /app

USER 1000
EXPOSE 7860
CMD ["uvicorn", "hf_manim_openenv.server:app", "--host", "0.0.0.0", "--port", "7860"]
