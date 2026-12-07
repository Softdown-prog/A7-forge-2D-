FROM mcr.microsoft.com/playwright/python:v1.56.0-noble
USER root
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates python3-venv \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/a7-python \
    && /opt/a7-python/bin/pip install --no-cache-dir "setuptools==80.9.0" "wheel==0.45.1" \
       "pytest==8.4.2" "Pillow==11.3.0" "playwright==1.56.0"
RUN mkdir -p /work /source.git
COPY --chmod=0755 a7-check.sh /usr/local/bin/a7-check
COPY --chmod=0755 a7-worker.sh /usr/local/bin/a7-worker
ENV PATH=/opt/a7-python/bin:$PATH HOME=/tmp/a7-home PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
WORKDIR /work
ENTRYPOINT ["/usr/local/bin/a7-worker"]
