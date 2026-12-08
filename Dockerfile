# Agent sandbox for gigkit.
# Started from the course Dockerfile (LaunchCodeAgenticEngineer/module_1/Dockerfile) and cut
# down to what this project needs. The entrypoint, settings.json and statusline.sh in docker/
# are unchanged copies from the course repo; they restore and save the Claude login through
# the claude-auth volume.
#
#   docker build -t agent-sandbox:gigkit .
#   docker run -it --rm -v "${PWD}:/workspace" -v "claude-auth:/claude-auth" agent-sandbox:gigkit

# --- general course setup -------------------------------------------------------------
FROM python:3.12-slim

WORKDIR /workspace

# git: the agent commits on its own branch / worktree. nodejs + npm: Claude Code runtime.
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    curl \
    git \
    bash \
    nano \
    procps \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code

RUN mkdir -p /root/.claude
COPY docker/settings.json /root/.claude/settings.json
COPY docker/statusline.sh /root/.claude/statusline.sh
COPY docker/docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /root/.claude/statusline.sh /usr/local/bin/docker-entrypoint.sh

# --- gigkit-specific -------------------------------------------------------------------
# gigkit itself is standard-library Python 3.12: no runtime packages to install.
# Dropped from the course image: the AI/web requirements.txt (anthropic, streamlit, pandas,
# google-*, slack_sdk, flask ...), OpenCode and ngrok. gigkit uses none of them, and ngrok
# would let the agent open a public tunnel out of the sandbox.
#
# Dev tools the agent needs to check its own work:
#   ruff      lint + format check (planned CI step)
#   coverage  test coverage of the unittest suite
#   zip/unzip inspect the buyer zips that "gigkit deliver" builds
RUN pip install --no-cache-dir ruff==0.8.4 coverage==7.6.10
RUN apt-get update && apt-get install -y --no-install-recommends zip unzip \
    && rm -rf /var/lib/apt/lists/*

# Order workspaces created inside the sandbox stay in /tmp (gone when the container exits),
# never in a real ~/Documents/gigs.
ENV GIGKIT_HOME=/tmp/gigs \
    PYTHONDONTWRITEBYTECODE=1

RUN echo 'export PS1="gigkit-sandbox:\\w# "' >> /root/.bashrc && \
    echo 'alias python="python3"' >> /root/.bashrc

ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["/bin/bash"]
