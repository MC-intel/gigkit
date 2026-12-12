#!/usr/bin/env python3
"""Allow-list egress proxy for the gigkit agent sandbox (HTTP CONNECT only, standard library).

The agent container sits on a Docker --internal network with no route to the internet. This
proxy is the only thing it can reach: it forwards CONNECT requests to hosts on the allow list
and answers 403 for everything else.  Run it with: python3 egress-proxy.py [port]
"""
import select
import socket
import socketserver
import sys

ALLOWED = {"api.anthropic.com": 443, "platform.claude.com": 443}  # model API + OAuth token refresh


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        line = self.rfile.readline(2048).decode("latin-1").strip()
        while self.rfile.readline(2048).strip():  # skip the request headers
            pass
        parts = line.split()
        if len(parts) < 2 or parts[0] != "CONNECT":
            return self.deny(line, "only CONNECT is supported")
        host, _, port = parts[1].rpartition(":")
        if ALLOWED.get(host) != int(port or 0):
            return self.deny(line, "host not on the allow list")
        try:
            upstream = socket.create_connection((host, int(port)), timeout=10)
        except OSError as exc:
            return self.deny(line, f"upstream failed: {exc}", code="502 Bad Gateway")
        print(f"ALLOW {line}", flush=True)
        self.wfile.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        self.wfile.flush()
        socks = [self.connection, upstream]
        while True:
            ready, _, _ = select.select(socks, [], [], 60)
            if not ready:
                break
            for s in ready:
                data = s.recv(65536)
                if not data:
                    return
                (upstream if s is self.connection else self.connection).sendall(data)

    def deny(self, line, why, code="403 Forbidden"):
        print(f"DENY  {line} ({why})", flush=True)
        self.wfile.write(f"HTTP/1.1 {code}\r\nContent-Length: 0\r\n\r\n".encode())


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 3128
    with Server(("0.0.0.0", port), Handler) as srv:
        srv.serve_forever()
