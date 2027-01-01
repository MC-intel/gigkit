#!/usr/bin/env python3
"""Hold the model login for the agents (ADR-010).

Agents send message calls here with a placeholder token; the real one is added on the way out and
never enters an agent container. Nothing else is forwarded.
"""

import http.client
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CREDENTIALS = "/claude-auth/.credentials.json"
UPSTREAM = "api.anthropic.com"
PORT = 8889
PATHS = ("/v1/messages", "/v1/messages/count_tokens")
DROP = {"host", "authorization", "x-api-key", "cookie", "content-length", "connection",
        "accept-encoding", "transfer-encoding", "proxy-authorization"}


def allowed(method: str, path: str) -> bool:
    return method == "POST" and path.split("?", 1)[0] in PATHS


def outgoing_headers(incoming, token: str) -> dict:
    headers = {k: v for k, v in incoming.items() if k.lower() not in DROP}
    headers["Authorization"] = f"Bearer {token}"
    betas = [b for k, v in headers.items() if k.lower() == "anthropic-beta" for b in v.split(",")]
    for key in [k for k in headers if k.lower() == "anthropic-beta"]:
        del headers[key]
    if "oauth-2025-04-20" not in betas:
        betas.append("oauth-2025-04-20")
    headers["anthropic-beta"] = ",".join(betas)
    return headers


def read_token() -> str:
    with open(CREDENTIALS, encoding="utf-8") as handle:
        return json.load(handle)["claudeAiOauth"]["accessToken"]


class Broker(BaseHTTPRequestHandler):
    def log_message(self, *args):  # never log headers or bodies
        pass

    def refuse(self, status: int):
        print(f"DENY {self.command} {self.path[:80]}", flush=True)
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        self.refuse(403)

    def do_POST(self):
        if not allowed(self.command, self.path):
            return self.refuse(403)
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        upstream = http.client.HTTPSConnection(UPSTREAM, timeout=600)
        try:
            upstream.request("POST", self.path, body, outgoing_headers(self.headers, read_token()))
            reply = upstream.getresponse()
            print(f"ALLOW {self.path[:80]} {reply.status}", flush=True)
            self.send_response(reply.status)
            for key, value in reply.getheaders():
                if key.lower() not in ("transfer-encoding", "content-length", "connection",
                                       "set-cookie"):
                    self.send_header(key, value)
            self.send_header("Connection", "close")
            self.end_headers()
            while chunk := reply.read1(65536):
                self.wfile.write(chunk)
                self.wfile.flush()
        except (OSError, KeyError, ValueError) as exc:
            print(f"ERROR {type(exc).__name__}", flush=True)
        finally:
            upstream.close()
            self.close_connection = True


if __name__ == "__main__":
    sys.exit(ThreadingHTTPServer(("0.0.0.0", PORT), Broker).serve_forever())
