# Running a coding agent on gigkit (sandbox setup)

gigkit's coding agent (Claude Code) runs inside a Docker container, never directly on the host.
The container sees this repository and nothing else from the machine.

## Build the image (once, and after Dockerfile changes)

    docker build -t agent-sandbox:gigkit .

The `.dockerignore` keeps the build context to `docker/` only, so no project file, `.git` data or
local credential file is copied into the image.

## Run the agent

From the repo root (or a git worktree of it):

    docker volume create claude-auth          # first time only
    docker run -it --rm \
      -v "${PWD}:/workspace" \
      -v "claude-auth:/claude-auth" \
      agent-sandbox:gigkit

Then inside the container: `claude`. The first run asks for a Claude login; the entrypoint saves
the credential to the `claude-auth` volume, so later containers start logged in.

For work that does not need the model (tests, lint, demo), cut the network off completely:

    docker run --rm --network none -v "${PWD}:/workspace" agent-sandbox:gigkit \
      python3 -m unittest discover -s tests

## Checks the agent can run inside the sandbox

| Command | What a pass means |
|---|---|
| `python3 -m unittest discover -s tests` | all unit tests pass (90 as of 2026-12-08) |
| `bin/gigkit demo --out /tmp/demo-report` | exit 0, every template quoted, built, checked and zipped |
| `ruff check .` | no lint errors (clean today; `ruff format --check .` still lists 22 files) |
| `coverage run -m unittest discover -s tests && coverage report` | test coverage |

## Boundary checks (run after changing the Dockerfile or the run command)

    docker run --rm --network none -v "${PWD}:/workspace" agent-sandbox:gigkit bash -c \
      'ls /workspace; ls /home /root/.ssh /root/Documents; mount | grep -E "workspace|claude-auth"'

Expected: the repo files in `/workspace`; `/home` empty; no `.ssh` or `Documents`; only the two
mounts. A file written to `/tmp` in one container is gone in the next; a file written to
`/workspace` shows up in the repo on the host.

## Security decisions

**Mounted:** only the repository root, at `/workspace`. The agent needs the source, the tests
and `.git` (it commits on its own branch). Nothing above the repo is mounted, so the host's
`~/.ssh`, `~/.config` (API tokens, gh login), the password vault, `~/Documents/gigs` (real
buyer orders) and other projects are out of reach.

**Ephemeral:** everything else in the container: `/tmp` (including `GIGKIT_HOME=/tmp/gigs`, so
workspaces the agent creates while testing never mix with real orders), installed-at-runtime
packages, `/root/.claude` session files, shell history. `--rm` deletes the container on exit.

**Persisted:** the repo through the bind mount (code, docs, commits) and the Claude login
through the `claude-auth` named volume, which stores only the credential file.

**In the image:** Python 3.12, git, Node + Claude Code, ruff, coverage, zip/unzip. gigkit
itself is standard library only. The course image's AI/web libraries, OpenCode and ngrok
were left out because gigkit does not use them and ngrok would let the agent open a public
tunnel.

**No secrets in the image or repo:** no API keys are baked in; the login lives only in the
volume. `.dockerignore` keeps the build context to `docker/`.

**Remaining risks**
- Network egress is open while Claude runs (it needs the API), so a prompt-injected agent
  could still send repository contents out. Mitigation: no secrets in the repo, review diffs,
  and `--network none` for every step that does not need the model.
- The agent runs as root inside the container and can rewrite anything in the repo,
  including `.git` history and other branches. Mitigation: work on branches/worktrees, review
  and push from the host, protected `main` on GitHub.
- Any container that mounts `claude-auth` can use the stored login.
- `npm install -g @anthropic-ai/claude-code` and the apt packages are not pinned, so a rebuild
  can pull a different version.

## Memory: keep knowledge and reference read only

The agent runs as root, so `chmod` does not stop it. Mount the two folders read only:

    docker run -it --rm \
      -v "${PWD}:/workspace" \
      -v "${PWD}/.memory/knowledge:/workspace/.memory/knowledge:ro" \
      -v "${PWD}/.memory/reference:/workspace/.memory/reference:ro" \
      -v "claude-auth:/claude-auth" \
      agent-sandbox:gigkit

Check: `touch .memory/knowledge/x` must fail with "Read-only file system".
