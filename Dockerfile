# Image for k0s (rrchnm-systems/k8s-django app contract): Gunicorn on 8000,
# uid 10001, read-only root filesystem, media on a volume at /app/mediafiles.
FROM ghcr.io/astral-sh/uv:0.12.18@sha256:3adc3706091ce7c2fe595e669628caedd6d951551b92b258b7e7dbe06d9440bc AS uv

FROM python:3.12-slim-trixie@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016 AS base
COPY --from=uv /uv /usr/local/bin/uv

ENV PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    UV_PROJECT_ENVIRONMENT=/venv \
    PATH=/venv/bin:$PATH \
    DJANGO_READ_DOT_ENV_FILE=False

WORKDIR /app

# Install the locked production environment before copying application code so
# dependency layers remain cached when only source files change.
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY . ./

# Hermetic CI gate: in-memory SQLite and no network; CI builds this target and
# discards it.
FROM base AS test
ENV DJANGO_SECRET_KEY=ci-only-secret-key-with-more-than-fifty-characters-for-django \
    DATABASE_URL=sqlite:///:memory:
RUN uv sync --locked --group dev --no-install-project \
    && python manage.py check \
    && python manage.py makemigrations --check --dry-run \
    && python -m pytest

FROM base AS runtime
# Empty until the shared workflow passes the triggering commit.
ARG SOURCE_SHA=""
ENV SOURCE_SHA=$SOURCE_SHA
RUN DJANGO_SECRET_KEY=build python manage.py collectstatic --no-input \
    && mkdir -p mediafiles && chown 10001:10001 mediafiles
USER 10001:10001
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health/', timeout=4).status == 200 else 1)"

# No control socket: it needs a writable $HOME, and nothing here uses gunicornc.
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "4", "--access-logfile", "-", "--no-control-socket"]
