#!/usr/bin/env python3
"""HTTPS-only forward proxy that reaches the model API and nothing else.

Agent containers sit on an internal Docker network; this is their only way out.
"""

import asyncio
import sys

ALLOWED = (".anthropic.com", ".claude.com")
PORT = 8888


def allowed(host: str, port: str) -> bool:
    return port == "443" and ("." + host.lower()).endswith(ALLOWED)


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except OSError:
        pass
    finally:
        writer.close()


async def handle(reader, writer):
    try:
        head = await reader.readuntil(b"\r\n\r\n")
        method, target = head.split(b" ", 2)[:2]
        host, _, port = target.decode("ascii", "replace").rpartition(":")
        if method != b"CONNECT" or not allowed(host, port):
            print(f"DENY {method.decode()} {target.decode('ascii', 'replace')[:100]}", flush=True)
            writer.write(b"HTTP/1.1 403 Forbidden\r\n\r\n")
            writer.close()
            return
        print(f"ALLOW {host}", flush=True)
        up_reader, up_writer = await asyncio.open_connection(host, int(port))
        writer.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
        await asyncio.gather(pipe(reader, up_writer), pipe(up_reader, writer))
    except (OSError, ValueError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        writer.close()


async def main():
    server = await asyncio.start_server(handle, "0.0.0.0", PORT)
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
