FROM python:3.11-slim-bookworm@sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1 AS package

ENV VIRTUAL_ENV=/opt/a7/venv
ENV PATH="${VIRTUAL_ENV}/bin:${PATH}" PIP_DISABLE_PIP_VERSION_CHECK=1
RUN python -m venv "${VIRTUAL_ENV}"
COPY pyproject.toml /package/
WORKDIR /package
RUN python -c 'import pathlib,tomllib; p=tomllib.loads(pathlib.Path("pyproject.toml").read_text())["project"]; pathlib.Path("/requirements.txt").write_text("\n".join(p["dependencies"] + p["optional-dependencies"]["knowledge"] + p["optional-dependencies"]["drive"] + p["optional-dependencies"]["neural"])+"\n")' \
    && python -m pip install --no-cache-dir -r /requirements.txt 'setuptools==80.9.0'
COPY src/ /package/src/
COPY third_party/libmypaint/NOTICE.txt /package/third_party/libmypaint/
RUN python -m pip install --no-cache-dir --no-deps --no-build-isolation . \
    && python -m pip check

FROM scratch AS inputs
COPY runtime/a7_runtime/ /opt/a7/runtime/a7_runtime/
COPY examples/legacy_vending_machine_study.json examples/projectile_orb.json \
     examples/volumetric_skeleton_pirate_03.json examples/volumetric_skeleton_pirate_03.masks.json /opt/a7/inputs/examples/
COPY projects/terrania/ /opt/a7/inputs/projects/terrania/

FROM python:3.11-slim-bookworm@sha256:ef56ae98435cc40d8a27020b0b32a9941515acd5840f0fba34858bb34dd362d1
ARG A7_RUNTIME_SHA=local
LABEL org.opencontainers.image.source=https://github.com/Softdown-prog/A7-forge-2D- \
      org.opencontainers.image.revision="${A7_RUNTIME_SHA}"
ENV VIRTUAL_ENV=/opt/a7/venv \
    PATH="/opt/a7/venv/bin:${PATH}" \
    PYTHONPATH=/opt/a7/runtime \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    A7_RUNTIME_SHA="${A7_RUNTIME_SHA}"
RUN groupadd --gid 10001 forge \
    && useradd --uid 10001 --gid 10001 --no-create-home forge \
    && install -d -o 10001 -g 10001 -m 0700 /var/lib/a7-runtime
COPY --from=package /opt/a7/venv /opt/a7/venv
COPY --from=inputs --chown=10001:10001 /opt/a7 /opt/a7
USER 10001:10001
ENTRYPOINT ["python", "-m", "a7_runtime"]
CMD ["serve"]
