"""Rules for workspace and template names, which are used as folder names."""

import re

# One path component: no separators, and no leading dot (so no "." or "..")
# or dash (so a name is never mistaken for an option).
_SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")


def is_safe_name(name):
    return _SAFE_NAME.fullmatch(name) is not None
