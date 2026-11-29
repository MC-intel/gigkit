"""Package a workspace's work/ into a versioned zip with a draft delivery note.

Output goes to the workspace's dist/. Nothing is ever overwritten or sent.
"""

import hashlib
import os
import re
import stat
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path

from gigkit import check, templates, workspace
from gigkit.errors import GigkitError

MANIFEST = "MANIFEST"
_LEFT_OUT_FOLDERS = {"__pycache__", "samples"}
_LEFT_OUT_FILES = (".pyc", ".pyo")


@dataclass(frozen=True)
class Delivery:
    findings: list          # problems from check; if any, nothing was built
    zip_path: Path = None
    message_path: Path = None
    left_out: tuple = ()    # paths in work/ that are not in the zip


def deliver(name, templates_dir=templates.TEMPLATES_DIR):
    """Check a workspace and, only if it is clean, build the next version."""
    findings, _ = check.check(name, templates_dir)
    if findings:
        return Delivery(findings)

    path = workspace.gigs_home() / name
    files, left_out = _collect(path / "work")
    dist = path / "dist"
    if dist.is_symlink():
        raise GigkitError(f"{dist} is a symbolic link; not writing through it")
    dist.mkdir(exist_ok=True)

    stem = f"{name}-v{_next_version(dist, name)}"
    zip_path = dist / f"{stem}.zip"
    message_path = dist / f"{stem}-message.md"
    created = []
    try:
        # "x" mode fails rather than overwrite.
        with open(zip_path, "xb") as output:
            created.append(zip_path)
            _write_zip(output, files)
        with open(message_path, "x", encoding="utf-8") as output:
            created.append(message_path)
            output.write(_message(zip_path.name, [shown for shown, _ in files]))
    except BaseException:
        for made in created:  # never anything that was there before
            made.unlink(missing_ok=True)
        raise
    return Delivery([], zip_path, message_path, tuple(left_out))


def _collect(work):
    """Return ([(name in zip, path)], [names left out]) for work/.

    Only regular files are taken and links are never followed, so nothing
    outside work/ can get in.
    """
    files, left_out = [], []

    def fail(error):
        raise error  # better no zip than an incomplete one

    for root, folders, names in os.walk(work, onerror=fail):
        kept = []
        for entry in sorted(folders):
            path = Path(root) / entry
            if (entry.startswith(".") or entry.lower() in _LEFT_OUT_FOLDERS
                    or path.is_symlink()):
                left_out.append(path.relative_to(work).as_posix() + "/")
            else:
                kept.append(entry)
        folders[:] = kept
        for entry in names:
            path = Path(root) / entry
            shown = path.relative_to(work).as_posix()
            if (entry.startswith(".") or entry.lower().endswith(_LEFT_OUT_FILES)
                    or not stat.S_ISREG(path.lstat().st_mode)):
                left_out.append(shown)
                continue
            # One line per file in MANIFEST, and names that unpack anywhere.
            if not shown.isprintable() or "\\" in shown:
                raise GigkitError(f"rename this file before delivery: {shown!a}")
            if shown.split("/")[0].upper() == MANIFEST:
                raise GigkitError(
                    f"work/{shown} clashes with the {MANIFEST} added to the zip")
            files.append((shown, path))
    return sorted(files), sorted(left_out)


def _write_zip(output, files):
    """Write the files and a MANIFEST of their SHA-256 sums (sha256sum format)."""
    now = time.localtime()[:6]
    sums = []
    with zipfile.ZipFile(output, "w") as archive:
        def add(shown, data, mode=0o644):
            info = zipfile.ZipInfo(shown, now)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (stat.S_IFREG | mode) << 16
            archive.writestr(info, data)

        for shown, path in files:
            data = path.read_bytes()  # read once: the sum matches what is zipped
            sums.append(f"{hashlib.sha256(data).hexdigest()}  {shown}\n")
            add(shown, data, 0o755 if path.stat().st_mode & stat.S_IXUSR else 0o644)
        add(MANIFEST, "".join(sums).encode("utf-8"))


def _next_version(dist, name):
    """One more than the highest version with a zip or a message in dist/."""
    pattern = re.compile(re.escape(name) + r"-v(\d+)(?:\.zip|-message\.md)")
    matches = (pattern.fullmatch(entry.name) for entry in dist.iterdir())
    return 1 + max((int(m.group(1)) for m in matches if m), default=0)


def _message(zip_name, shown):
    top = sorted({s.split("/")[0] + ("/" if "/" in s else "") for s in shown})
    contents = "\n".join(f"- `{entry}`" for entry in top)
    return f"""<!-- Draft: review and edit before sending. gigkit has not sent anything. -->

Hello,

Your delivery is attached as `{zip_name}`. Unzip it and start with `README.md`.

It contains:

{contents}

`{MANIFEST}` lists a SHA-256 sum for each file, if you want to verify them.

Please try it and tell me if anything needs changing.

Thank you
"""
