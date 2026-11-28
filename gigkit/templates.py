"""Discover templates stored as gigkit/templates/<id>/template.json.

A template may also hold a files/ folder, copied into a new workspace's work/.
"""

import json
from dataclasses import dataclass
from pathlib import Path

from gigkit.errors import GigkitError
from gigkit.names import is_safe_name

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"


@dataclass(frozen=True)
class Template:
    id: str
    title: str
    test: tuple
    path: Path


def load_template(directory):
    manifest = directory / "template.json"
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise GigkitError(f"cannot read {manifest}: {exc}") from exc
    if not isinstance(data, dict):
        raise GigkitError(f"{manifest}: expected a JSON object")
    title = data.get("title")
    test = data.get("test")
    if not isinstance(title, str) or not title.strip():
        raise GigkitError(f"{manifest}: 'title' must be a non-empty string")
    if (not isinstance(test, list) or not test
            or not all(isinstance(arg, str) and arg for arg in test)):
        raise GigkitError(f"{manifest}: 'test' must be a non-empty list of strings")
    return Template(directory.name, title, tuple(test), directory)


def discover(templates_dir=TEMPLATES_DIR):
    """Return {id: Template} for every folder that has a template.json."""
    found = {}
    for directory in sorted(Path(templates_dir).iterdir()):
        if is_safe_name(directory.name) and (directory / "template.json").is_file():
            found[directory.name] = load_template(directory)
    return found
