FROM python:3.12-slim

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

# Lean Manim v0.19.0 + LaTeX (MathTex/dvisvgm) + FFmpeg runtime for fast Prime Sandbox VM boot
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    pkg-config \
    libcairo2-dev \
    libpango1.0-dev \
    ffmpeg \
    dvisvgm \
    texlive-latex-base \
    texlive-latex-recommended \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-science \
    cm-super-minimal \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir \
    manim==0.19.0 \
    numpy \
    pillow \
    scipy

RUN mkdir -p /opt/m2m /tmp/m2m_work
COPY probe.py /opt/m2m/probe.py
COPY smoke_scene.py /opt/m2m/smoke_scene.py

# Build-time verification: proves Manim ThreeDScene + MathTex + FFmpeg + PIL, with Manim
# running as the unprivileged `nobody` user exactly as it does for rollouts.
RUN python3 /opt/m2m/probe.py /opt/m2m/smoke_scene.py M2MBuildSmokeScene 90 | tee /tmp/m2m_build_probe.txt \
    && grep -q '"rendered": true, "isolated": true' /tmp/m2m_build_probe.txt \
    && rm -rf /opt/m2m/media /opt/m2m/frames /opt/m2m/home /tmp/m2m_build_probe.txt

WORKDIR /tmp/m2m_work
