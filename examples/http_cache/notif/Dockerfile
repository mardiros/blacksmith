FROM alpine:3.23
LABEL maintainer="guillaume@gauvr.it"

WORKDIR /app

RUN apk update && \
    apk add --no-cache \
    python3-dev \
    uv

COPY pyproject.toml uv.lock /app
RUN uv sync
COPY . /app
RUN uv sync

EXPOSE 8000
CMD ["uv", "run", "python", "src/notif/entrypoint.py"]
