"""The egress proxy lets agents reach the model API and nothing else."""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("proxy", ROOT / "scripts/egress-proxy.py")
proxy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proxy)


@pytest.mark.parametrize("host, port, expected", [
    ("api.anthropic.com", "443", True), ("platform.claude.com", "443", True),
    ("example.com", "443", False), ("anthropic.com.evil.example", "443", False),
    ("notanthropic.com", "443", False), ("api.anthropic.com", "80", False),
    ("github.com", "443", False),
])
def test_allowed(host, port, expected):
    assert proxy.allowed(host, port) is expected
