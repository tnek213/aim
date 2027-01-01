# Development tools image. Tools run through the shims in dev/bin, which exec
# into a container of this image that exits after a minute without use (see
# dev/bin/devtool and devtools-idle).

ARG UV_VERSION=0.14.0
ARG NODE_VERSION=24

FROM ghcr.io/astral-sh/uv:${UV_VERSION} AS uv

FROM node:${NODE_VERSION}-trixie-slim AS node

FROM debian:trixie-slim

ARG PYTHON_VERSION=3.15

RUN apt-get update \
 && apt-get install --yes --no-install-recommends ca-certificates fonts-dejavu-core fonts-adobe-sourcesans3 \
 && rm -rf /var/lib/apt/lists/*

COPY --from=uv /uv /uvx /usr/local/bin/

# Node runs the npm-based dev tools, such as markdownlint. Their versions come
# from the lock files in dev/, like the Python tools come from uv.lock.
COPY --from=node /usr/local/bin/node /usr/local/bin/
COPY --from=node /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/npm
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && ln -s ../lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

# Python lives outside any home directory so it works for whatever uid the
# shim runs the container as. It is put on PATH, where uv finds it as a system
# interpreter. Tools such as ruff and ty come from the project's uv.lock.
ENV UV_PYTHON_INSTALL_DIR=/opt/uv-python \
    UV_PYTHON_BIN_DIR=/usr/local/bin
RUN uv python install --no-cache --default "${PYTHON_VERSION}"

COPY devtools-idle devtools-run /usr/local/bin/

# /cache is mounted as a named volume by the shim. Docker copies this mode into
# a new volume, so any uid can write to it. Other Python versions a project
# asks for are downloaded into it on demand.
RUN mkdir -m 1777 /cache
ENV HOME=/cache/home \
    NPM_CONFIG_UPDATE_NOTIFIER=false \
    XDG_CACHE_HOME=/cache \
    UV_CACHE_DIR=/cache/uv \
    UV_PYTHON_INSTALL_DIR=/cache/python \
    UV_LINK_MODE=copy \
    RUFF_CACHE_DIR=/cache/ruff

CMD ["devtools-idle"]
