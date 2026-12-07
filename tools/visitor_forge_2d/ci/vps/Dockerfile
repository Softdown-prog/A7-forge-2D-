FROM mcr.microsoft.com/playwright/python:v1.56.0-noble
USER root
RUN apt-get update && apt-get install -y --no-install-recommends git util-linux ca-certificates python3-venv \
    && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/a7-python \
    && /opt/a7-python/bin/pip install --no-cache-dir "setuptools==80.9.0" "wheel==0.45.1" \
       "pytest==8.4.2" "Pillow==11.3.0" "playwright==1.56.0"
RUN mkdir -p /state /home/a7 && chown -R 10001:10001 /state /home/a7 /opt/a7-python
COPY --chmod=0755 a7-check.sh /usr/local/bin/a7-check
COPY --chmod=0755 a7-vps-ci.sh /usr/local/bin/a7-vps-ci
ENV PATH=/opt/a7-python/bin:$PATH HOME=/home/a7 PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
WORKDIR /state
ENTRYPOINT ["/usr/local/bin/a7-vps-ci"]
CMD ["--loop"]
