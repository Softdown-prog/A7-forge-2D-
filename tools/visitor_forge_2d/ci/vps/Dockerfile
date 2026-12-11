# Build only via a7-build-worker.sh, which proves the operator-selected local
# image ID and creates the local-only alias used here. No registry fallback.
ARG A7_BROWSER_BASE=localhost/a7-ci-browser-base:required
FROM ${A7_BROWSER_BASE}
ARG A7_BROWSER_BASE_ID
LABEL org.opencontainers.image.base.name="panel-dev-toolbox:browser" \
      io.softdown.a7-ci.chromium-base-id="${A7_BROWSER_BASE_ID}" \
      io.softdown.a7-ci.parallel-unit-tests="1"
USER root
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers
RUN command -v git && command -v python3 \
    && python3 -c 'import pathlib, ssl; p=ssl.get_default_verify_paths().cafile; assert p and pathlib.Path(p).is_file(), "approved base must provide a trusted CA bundle"' \
    && python3 -m venv /opt/a7-python \
    && /opt/a7-python/bin/pip install --no-cache-dir "setuptools==80.9.0" "wheel==0.45.1" \
       "pytest==8.4.2" "pytest-xdist==3.8.0" "execnet==2.1.1" "Pillow==13.0.0" "numpy==2.2.6" "playwright==1.56.0"
RUN mkdir -p /work /source.git
COPY --chmod=0644 a7_browser_workspace.py /tmp/a7_browser_workspace.py
RUN purelib=$(/opt/a7-python/bin/python -c 'import sysconfig; print(sysconfig.get_path("purelib"))') \
    && install -m 0644 /tmp/a7_browser_workspace.py "$purelib/a7_browser_workspace.py" \
    && rm /tmp/a7_browser_workspace.py
COPY --chmod=0755 smoke-browser-plugin.sh /usr/local/bin/a7-smoke-browser-plugin
COPY --chmod=0755 a7-check.sh /usr/local/bin/a7-check
COPY --chmod=0755 a7-worker.sh /usr/local/bin/a7-worker
COPY --chmod=0644 a7-browser-check.py /usr/local/bin/a7-browser-check.py
ENV PATH=/opt/a7-python/bin:$PATH HOME=/tmp/a7-home PIP_NO_INDEX=1 PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1
HEALTHCHECK NONE
USER 10001:10001
RUN python /usr/local/bin/a7-browser-check.py
WORKDIR /work
ENTRYPOINT ["/usr/local/bin/a7-worker"]
