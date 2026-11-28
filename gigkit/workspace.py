"""Create and list order workspaces under $GIGKIT_HOME."""

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path

from gigkit import templates
from gigkit.errors import GigkitError
from gigkit.names import is_safe_name


def gigs_home():
    """$GIGKIT_HOME, or ~/Documents/gigs when unset or empty."""
    value = os.environ.get("GIGKIT_HOME") or "~/Documents/gigs"
    return Path(value).expanduser()


def create(template_id, name, templates_dir=templates.TEMPLATES_DIR):
    """Create a workspace and return its path. Never touches an existing one."""
    if not is_safe_name(name):
        raise GigkitError(
            f"unsafe name {name!r}: use 1-64 letters, digits, '.', '_' or '-', "
            "starting with a letter or digit")
    available = templates.discover(templates_dir)
    if template_id not in available:
        raise GigkitError(
            f"unknown template {template_id!r} (available: {', '.join(available)})")
    template = available[template_id]

    home = gigs_home()
    home.mkdir(parents=True, exist_ok=True)
    path = home / name
    try:
        path.mkdir()  # atomic: fails if anything, even a dead symlink, is there
    except FileExistsError:
        raise GigkitError(f"{path} already exists; not overwriting it") from None

    try:
        (path / "work").mkdir()
        (path / "samples").mkdir()
        files = template.path / "files"
        if files.is_dir():
            shutil.copytree(files, path / "work", dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        order = {
            "template": template.id,
            "name": name,
            "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "status": "new",
        }
        (path / "order.json").write_text(
            json.dumps(order, indent=2) + "\n", encoding="utf-8")
    except BaseException:
        shutil.rmtree(path, ignore_errors=True)  # only the folder made above
        raise
    return path


def list_orders():
    """Return (orders, problems) for the workspaces in the gigs home.

    Folders without an order.json are not workspaces and are skipped. An
    unreadable order.json is reported in problems instead of hiding the rest.
    """
    home = gigs_home()
    orders, problems = [], []
    if not home.exists():
        return orders, problems
    for path in sorted(home.iterdir()):
        manifest = path / "order.json"
        try:
            if not manifest.is_file():
                continue
            data = json.loads(manifest.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("expected a JSON object")
        except (OSError, ValueError) as exc:
            problems.append(f"{manifest}: {exc}")
            continue
        order = {key: str(data.get(key, "?"))
                 for key in ("template", "created", "status")}
        order["name"] = path.name  # the folder is what commands act on
        orders.append(order)
    return orders, problems
