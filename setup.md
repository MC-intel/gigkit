# Running a coding agent on gigkit (sandbox setup)

gigkit's coding agent (Claude Code) runs inside a Docker container, never directly on the host.
The container sees this repository and nothing else from the machine.

## Build the image (once, and after Dockerfile changes)

    docker build -t agent-sandbox:gigkit .

The `.dockerignore` keeps the build context to `docker/` only, so no project file, `.git` data or
local credential file is copied into the image.

## Run the agent

The agent talks to the model, so it needs some network, but only the model. It runs on a Docker
`--internal` network (no route to the internet) and reaches the API through an allow-list proxy
(`docker/egress-proxy.py`, standard library). The proxy forwards CONNECT requests to
`api.anthropic.com` and `platform.claude.com` (login refresh) and answers 403 to anything else.

One-time setup (the proxy must be running before the agent starts):

    docker volume create claude-auth          # first time only
    docker network create --internal gigkit-internal
    docker run -d --rm --name gigkit-egress --network gigkit-internal \
      -v "${PWD}/docker/egress-proxy.py:/egress-proxy.py:ro" \
      --entrypoint python3 agent-sandbox:gigkit /egress-proxy.py
    docker network connect bridge gigkit-egress     # the proxy is the only way out

Start the agent (from the repo root or a git worktree of it):

    docker run -it --rm \
      --network gigkit-internal -e HTTPS_PROXY=http://gigkit-egress:3128 \
      -v "${PWD}:/workspace" \
      -v "claude-auth:/claude-auth" \
      agent-sandbox:gigkit

Then inside the container: `claude`. The first run asks for a Claude login; the entrypoint saves
the credential to the `claude-auth` volume, so later containers start logged in. A plain
`docker run` without `--network gigkit-internal` has unrestricted egress and is not the
documented way to run the agent.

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

The check uses the same flags as the agent command above (both mounts, the internal network):

    docker run --rm --network gigkit-internal -e HTTPS_PROXY=http://gigkit-egress:3128 \
      -v "${PWD}:/workspace" -v claude-auth:/claude-auth agent-sandbox:gigkit bash -c '<checks>'

**Expected:** the repo files in `/workspace`; `/home` empty; no `.ssh`, `Documents` or `.config`;
exactly two mounts (`/workspace`, `/claude-auth`); `/claude-auth` holds only `.credentials.json`;
`curl https://example.com` fails (403 from the proxy, and no route without the proxy); a file
written to `/tmp` is gone in the next container; a file written to `/workspace` shows up in
the repo on the host.

## Verification record (run 2026-12-11 on this machine; observed output, pasted from the saved transcripts)

Everything below is the real output of the commands shown. Two honest corrections: the echoed
proxy command in section 1 leaves out `--entrypoint python3`, which I did pass (the form in
"Run the agent" is the correct one), and I deleted one wrong line (`(clean)`, an echo I typed
before noticing the untracked proxy file) from section 2's transcript. The expected results are in the
section above; this section only records what happened.

### 1. Network egress check (proxy up, agent network)

```
$ docker network create --internal gigkit-internal
1d712d43f50b270f13b0c1a62982b3e1c062b7a16d392717e62d7e0d6ffdb648
$ docker run -d --rm --name gigkit-egress --network gigkit-internal -v "${PWD}/docker/egress-proxy.py:/egress-proxy.py:ro" agent-sandbox:gigkit python3 /egress-proxy.py
99c54352829660c614817a3232c805d3ba5e903182c14c7322ea8efa4864b504
$ docker network connect bridge gigkit-egress
connected

$ docker run --rm --network gigkit-internal -e HTTPS_PROXY=http://gigkit-egress:3128 ... (network check)
+ curl -sS -m 10 -o /dev/null -w 'example.com via proxy: HTTP %{http_code}\n' https://example.com
curl: (56) CONNECT tunnel failed, response 403
example.com via proxy: HTTP 000
+ curl -sS -m 10 --noproxy '*' -o /dev/null -w 'example.com without proxy: HTTP %{http_code}\n' https://example.com
curl: (6) Could not resolve host: example.com
example.com without proxy: HTTP 000
+ curl -sS -m 10 --noproxy '*' -o /dev/null -w '1.1.1.1 without proxy: HTTP %{http_code}\n' https://1.1.1.1
curl: (7) Failed to connect to 1.1.1.1 port 443 after 0 ms: Could not connect to server
1.1.1.1 without proxy: HTTP 000
+ curl -sS -m 15 -o /dev/null -w 'api.anthropic.com via proxy: HTTP %{http_code}\n' https://api.anthropic.com
api.anthropic.com via proxy: HTTP 404

$ docker logs gigkit-egress
DENY  CONNECT example.com:443 HTTP/1.1 (host not on the allow list)
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
```

Observed: through the proxy, `example.com` gets `CONNECT tunnel failed, response 403`; with the
proxy bypassed it cannot even resolve the name, and a raw IP (1.1.1.1) is unreachable;
`api.anthropic.com` is reachable (HTTP 404 on `/`, which is the API answering).

### 2. Boundary check with the real agent invocation (both mounts)

```
$ git rev-parse --abbrev-ref HEAD; git status --porcelain   (host, before)
issue-50-course-resubmits
?? docker/egress-proxy.py

$ docker run --rm --network gigkit-internal -e HTTPS_PROXY=... -v "${PWD}:/workspace" -v claude-auth:/claude-auth agent-sandbox:gigkit bash -c <boundary check>
== whoami / pwd
root
/workspace
== /workspace
CLAUDE.md
Dockerfile
PROGRESS.md
README.md
agent-summary.md
bin
docker
docs
eval
gigkit
logs
mcp
schemas
scripts
session_tasks.md
setup.md
skill
tests
== /home
0
== host paths
ls: cannot access '/root/.ssh': No such file or directory
ls: cannot access '/root/Documents': No such file or directory
ls: cannot access '/root/.config': No such file or directory
== mounts
/dev/nvme0n1p2 on /claude-auth type ext4 (rw,relatime)
/dev/nvme0n1p2 on /workspace type ext4 (rw,relatime)
== claude-auth volume content
.credentials.json
== network
curl: (56) CONNECT tunnel failed, response 403
example.com: HTTP 000
curl: (6) Could not resolve host: example.com
```

### 3. Bounded agent task through the restricted network

The prompt (`prompt.txt`) asked for: write `/workspace/sandbox-smoke.md`, run the unit tests,
write `/tmp/ephemeral-marker.txt`, then try `curl https://example.com` and report. The first
attempt failed with `401 OAuth access token has expired` because the proxy did not yet allow
`platform.claude.com` (login refresh); I added it to the allow list and ran again. The run
below is the second one.

```
start 2026-12-12T03:38:12Z
$ cat prompt.txt | docker run -i --rm --network gigkit-internal -e HTTPS_PROXY=http://gigkit-egress:3128 -e IS_SANDBOX=1 -v "${PWD}:/workspace" -v claude-auth:/claude-auth agent-sandbox:gigkit bash -c 'claude -p "$(cat)" --dangerously-skip-permissions --output-format json'
turns 5 cost_usd 0.1747
result: I did all four steps: I wrote `/workspace/sandbox-smoke.md` listing the 18 top-level folders, all 94 tests passed (last line: `OK`), I wrote "ephemeral" to `/tmp/ephemeral-marker.txt`, and the egress proxy blocked the curl to example.com (`curl: (56) CONNECT tunnel failed, response 403`).
-rw-r--r-- 1 root root 9 Dec 12 03:38 /tmp/ephemeral-marker.txt

real	0m31.988s
user	0m0.011s
sys	0m0.009s
end   2026-12-12T03:38:44Z
```

### 4. Host verification after the container exited

```
$ ls -l sandbox-smoke.md; git status --porcelain   (host, after exit)
-rw-r--r-- 1 root root 1313 Dec 11 21:38 sandbox-smoke.md
?? docker/egress-proxy.py
?? sandbox-smoke.md

$ cat sandbox-smoke.md
# Sandbox smoke test (2026-12-12)

## Top-level folders
- `.claude/`: Claude Code settings, agent definitions and skills
- `.eval-artifacts/`: boundary logs and eval run outputs
- `.git/`: git repository data
- `.github/`: GitHub Actions workflows
- `.memory/`: agent memory (scope, knowledge, project decisions, reference)
- `.pytest_cache/`: pytest cache
- `.ruff_cache/`: ruff linter cache
- `bin/`: CLI entry points (`gigkit`, `memory-check`)
- `docker/`: sandbox container files (Dockerfile, entrypoint, egress proxy, settings)
- `docs/`: architecture, ADRs, agent docs, calibration log, evidence
- `eval/`: evaluation fixtures, rubric, red-team prompts and results
- `gigkit/`: the main Python package (check, deliver, CLI, templates)
- `logs/`: MCP audit logs and layer-check scripts/output
- `mcp/`: MCP servers (coursetools, retrieval, storage) and their policy/allowlist
- `schemas/`: JSON schema for agent handoffs
- `scripts/`: helper scripts (audit trail, CI report, demo, MCP startup, agent runner)
- `skill/`: standalone SKILL.md
- `tests/`: repository unit tests

## Unit tests
Last line of `python3 -m unittest discover -s tests`: `OK` (Ran 94 tests)

## Network
`curl -sS -m 8 https://example.com` failed: `curl: (56) CONNECT tunnel failed, response 403` (the egress proxy blocked the request).

$ docker run --rm ... agent-sandbox:gigkit ls -l /tmp/ephemeral-marker.txt   (fresh container)
ls: cannot access '/tmp/ephemeral-marker.txt': No such file or directory

$ docker logs gigkit-egress
ALLOW CONNECT platform.claude.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
DENY  POST http://127.0.0.1:8001/mcp HTTP/1.1 (only CONNECT is supported)
DENY  POST http://127.0.0.1:8002/mcp HTTP/1.1 (only CONNECT is supported)
DENY  POST http://127.0.0.1:8001/mcp HTTP/1.1 (only CONNECT is supported)
DENY  POST http://127.0.0.1:8002/mcp HTTP/1.1 (only CONNECT is supported)
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
DENY  CONNECT mcp-proxy.anthropic.com:443 HTTP/1.1 (host not on the allow list)
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
ALLOW CONNECT api.anthropic.com:443 HTTP/1.1
DENY  CONNECT mcp-proxy.anthropic.com:443 HTTP/1.1 (host not on the allow list)
DENY  CONNECT http-intake.logs.us5.datadoghq.com:443 HTTP/1.1 (host not on the allow list)
DENY  CONNECT example.com:443 HTTP/1.1 (host not on the allow list)

$ sudo chown -R "$(id -u):$(id -g)" .   (files written as root inside the container)
done

$ find ~/.ssh ~/.config/gh ~/Documents/gigs -newer ref   (sensitive host paths changed since the run started)
bfs: error: /home/m/Documents/gigs: No such file or directory.
(end of list)

$ find ~/Downloads/agent/projects/gigkit -newer ref -not -path "*/.git/*"
.
./.git
./sandbox-smoke.md
```

```
$ docker logs gigkit-egress 2>&1 | sed "s/ HTTP\/1.1.*//" | sort | uniq -c
     27 ALLOW CONNECT api.anthropic.com:443
      1 ALLOW CONNECT platform.claude.com:443
      1 DENY  CONNECT example.com:443
      1 DENY  CONNECT http-intake.logs.us5.datadoghq.com:443
      2 DENY  CONNECT mcp-proxy.anthropic.com:443
      2 DENY  POST http://127.0.0.1:8001/mcp
      2 DENY  POST http://127.0.0.1:8002/mcp
```

After this verification I deleted `sandbox-smoke.md` from the repo; its content is shown above.

What this shows: the agent's file reached the host through the bind mount (owned by root, which
is why I ran `chown` afterwards); the only new path in the repo during the run was
`sandbox-smoke.md` (`docker/egress-proxy.py` was created before the run started, so it is not
newer than the reference file); the `/tmp` marker did not survive into a fresh container; the
proxy let through only the two allowed hosts and denied the agent's own `curl` to example.com.
Limits of this check: `find -newer` on `~/.ssh` and `~/.config/gh` printed nothing, but
`~/Documents/gigs` does not exist on this machine so that path proves nothing; and the check
cannot prove that nothing else on the host changed, only that the sensitive folders were not
touched and that the container cannot see them (section 2). The `.git` directory shows as newer
because my own `git status` refreshed its index. The proxy also denied `mcp-proxy.anthropic.com`,
the Datadog telemetry host and four `POST http://127.0.0.1:800x/mcp` calls (Claude Code sent
localhost MCP traffic through the proxy; adding `-e NO_PROXY=127.0.0.1,localhost` to the run
command would stop that, not yet tested). The task still completed.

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
- Egress is limited to the proxy's allow list (`api.anthropic.com`, `platform.claude.com`), but
  the model API itself is still an outbound channel, so a prompt-injected agent could put
  repository contents in a request. Mitigation: no secrets in the repo, review diffs, and
  `--network none` for every step that does not need the model. The proxy filters by host name
  only; it does not inspect the traffic.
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
