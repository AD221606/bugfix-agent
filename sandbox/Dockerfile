FROM python:3.12-slim

# Install basic development tools
RUN apt-get update && apt-get install -y \
    git \
    ripgrep \
    && rm -rf /var/lib/apt/lists/*

# Create an unprivileged user
RUN useradd -m -u 1000 runner

# Create repository workspace
RUN mkdir -p /work && chown runner:runner /work

WORKDIR /work

RUN pip install --no-cache-dir pytest

USER runner