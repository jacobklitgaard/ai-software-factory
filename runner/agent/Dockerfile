FROM node:20-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates \
 && rm -rf /var/lib/apt/lists/* \
 && git config --system --add safe.directory /workspace

ARG CLAUDE_CODE_VERSION=latest
RUN npm install -g @anthropic-ai/claude-code@${CLAUDE_CODE_VERSION}

ENV DISABLE_AUTOUPDATER=1 \
    CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1 \
    GIT_AUTHOR_NAME="factory-agent" \
    GIT_AUTHOR_EMAIL="factory-agent@localhost" \
    GIT_COMMITTER_NAME="factory-agent" \
    GIT_COMMITTER_EMAIL="factory-agent@localhost"

RUN mkdir -p /workspace /task /home/node/.claude \
 && chown -R node:node /workspace /home/node
USER node
WORKDIR /workspace