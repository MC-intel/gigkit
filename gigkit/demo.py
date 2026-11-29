"""Run every command on synthetic data and write a report and a transcript.

All work happens in a temporary GIGKIT_HOME, so real orders are never touched.
Nothing is sent.
"""

import html
import os
import shlex
import subprocess
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from gigkit import templates
from gigkit.errors import GigkitError

REPORT = "index.html"
TRANSCRIPT = "transcript.txt"
SAMPLE_TEMPLATE = "csv-automation"
SAMPLE_TIMEOUT = 120  # seconds

_ROOT = Path(__file__).resolve().parent.parent
_GIGKIT = _ROOT / "bin" / "gigkit"

# Files written into a template that cannot pass check as generated.
_ADDED_FILES = {
    "blank": {
        "README.md": "# Greeting\n\nA made-up delivery for the gigkit demo.\n",
        "greeting.py": 'def greet(name):\n    return f"Hello, {name}!"\n',
        "tests/__init__.py": "",
        "tests/test_greeting.py": (
            "import unittest\n\n"
            "from greeting import greet\n\n\n"
            "class GreetTests(unittest.TestCase):\n"
            "    def test_greet(self):\n"
            '        self.assertEqual(greet("Ada"), "Hello, Ada!")\n'),
    },
}

# (file, sample text, made-up text) for templates whose sample copy check refuses.
_REPLACED_TEXT = {
    "landing-page": [("index.html", old, new) for old, new in (
        ("Example Studio: a short line about what you do",
         "Maple Repairs: bicycle repairs in a day"),
        ("One or two sentences that describe the business.",
         "A made-up bicycle repair shop, used by the gigkit demo."),
        ("Example Studio", "Maple Repairs"),
        ("Say what you offer in one clear sentence", "Your bicycle, fixed in a day"),
        ("Follow it with who it is for and why they should care.",
         "For riders who need to get to work tomorrow."),
        ("First service", "Tune-up"),
        ("Second service", "Flat tyres"),
        ("Third service", "Brakes"),
        ("What the customer gets and how long it takes.",
         "Checked, adjusted and ready the same day."),
        ("A few sentences about the people behind the business.",
         "Two imaginary mechanics who like quiet chains."),
        ("hello@example.com", "shop@example.org"),
    )],
}


@dataclass
class Step:
    command: str
    output: str
    code: int


@dataclass
class Result:
    template: str
    title: str
    as_generated: Step = None   # first check, only if content was added after it
    check: Step = None
    deliver: Step = None
    zip_name: str = ""
    contents: list = field(default_factory=list)
    message: str = ""

    @property
    def ok(self):
        return (self.check.code == 0 and self.deliver.code == 0
                and bool(self.zip_name))


@dataclass
class Sample:
    step: Step
    report: str = ""
    merged: str = ""

    @property
    def ok(self):
        return self.step.code == 0 and bool(self.report)


class _Session:
    """Run commands against a temporary gigs home and keep a transcript."""

    def __init__(self, tmp):
        self.cwd = Path(tmp)
        self.home = self.cwd / "gigs"
        self.env = dict(os.environ, GIGKIT_HOME=str(self.home),
                        PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1",
                        PYTHONIOENCODING="utf-8")
        self.lines = []

    def clean(self, text):
        """Replace local paths, which mean nothing to a reader and name the user."""
        for path, shown in ((self.home.resolve(), "$GIGKIT_HOME"),
                            (self.home, "$GIGKIT_HOME"),
                            (_ROOT, "<gigkit>"),
                            (Path.home(), "~")):
            if len(path.parts) > 1:  # never replace every "/"
                text = text.replace(str(path), shown)
        return text

    def note(self, text):
        self.lines.append(f"# {text}\n\n")

    def run(self, shown, command, cwd=None, timeout=None):
        try:
            done = subprocess.run(
                command, cwd=cwd or self.cwd, env=self.env, timeout=timeout,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT)
        except subprocess.TimeoutExpired:
            raise GigkitError(f"demo: {shown!r} did not finish in time") from None
        step = Step(shown, self.clean(done.stdout.decode("utf-8", "replace")),
                    done.returncode)
        status = f"(exit status {step.code})\n" if step.code else ""
        self.lines.append(f"$ {step.command}\n{step.output}{status}\n")
        return step

    def gigkit(self, *args):
        # check has its own time limit for the tests it runs.
        return self.run(shlex.join(["gigkit", *args]),
                        [sys.executable, str(_GIGKIT), *args])


def _add_content(template_id, work):
    """Write the made-up content for this template into work/."""
    for name, text in _ADDED_FILES.get(template_id, {}).items():
        path = work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    for name, old, new in _REPLACED_TEXT.get(template_id, []):
        path = work / name
        # Text that has changed in the template shows up as a failed check.
        if path.is_file():
            path.write_text(path.read_text(encoding="utf-8").replace(old, new),
                            encoding="utf-8")


def _order(session, template):
    """new, check and deliver one template."""
    name = f"demo-{template.id}"
    result = Result(template.id, template.title)
    session.gigkit("new", template.id, name)
    work = session.home / name / "work"
    if template.id in _ADDED_FILES or template.id in _REPLACED_TEXT:
        result.as_generated = session.gigkit("check", name)
        _add_content(template.id, work)
        session.note(f"the demo adds made-up content to {template.id}'s work/")
    result.check = session.gigkit("check", name)
    result.deliver = session.gigkit("deliver", name)

    dist = session.home / name / "dist"
    for path in sorted(dist.glob("*.zip")):
        result.zip_name = path.name
        with zipfile.ZipFile(path) as archive:
            result.contents = [(info.filename, info.file_size)
                               for info in archive.infolist()]
    for path in sorted(dist.glob("*-message.md")):
        result.message = path.read_text(encoding="utf-8")
    return result


def _sample(session):
    """Run the csv-automation sample, after delivery so its output is not zipped."""
    name = f"demo-{SAMPLE_TEMPLATE}"
    work = session.home / name / "work"
    step = session.run(
        f'cd "$GIGKIT_HOME/{name}/work" && python3 merge_csv.py sample',
        [sys.executable, "merge_csv.py", "sample"], cwd=work,
        timeout=SAMPLE_TIMEOUT)
    sample = Sample(step)
    if step.code == 0:
        sample.report = (work / "output" / "report.txt").read_text(encoding="utf-8")
        sample.merged = (work / "output" / "merged.csv").read_text(
            encoding="utf-8-sig")
    return sample


def _block(text):
    return f"<pre>{html.escape(text)}</pre>"


def _step(step):
    verdict = "passed" if step.code == 0 else f"exit status {step.code}"
    return (f"<p><code>{html.escape(step.command)}</code> ({verdict})</p>"
            + _block(step.output))


def _section(result):
    escaped = html.escape(result.template)
    verdict = ('<span class="ok">delivered</span>' if result.ok
               else '<span class="bad">failed</span>')
    parts = [f'<section id="{escaped}">',
             f"<h2>{escaped}: {verdict}</h2>",
             f"<p>{html.escape(result.title)}</p>"]
    if result.as_generated:
        parts += ["<h3>Check as generated</h3>",
                  _step(result.as_generated),
                  "<p>The demo then added made-up content and checked again.</p>"]
    parts += ["<h3>Check</h3>", _step(result.check),
              "<h3>Deliver</h3>", _step(result.deliver)]
    if result.zip_name:
        rows = "".join(
            f"<tr><td>{html.escape(name)}</td><td>{size}</td></tr>"
            for name, size in result.contents)
        parts += [f"<h3>Zip contents: {html.escape(result.zip_name)}</h3>",
                  f"<table><tr><th>File</th><th>Bytes</th></tr>{rows}</table>"]
    else:
        parts.append("<p>No zip was built.</p>")
    if result.message:
        parts += ["<h3>Draft delivery note (not sent)</h3>", _block(result.message)]
    parts.append("</section>")
    return "\n".join(parts)


def _report(results, sample):
    summary = "".join(
        f'<tr><td><a href="#{html.escape(r.template)}">{html.escape(r.template)}</a></td>'
        f"<td>{'clean' if r.check.code == 0 else 'not ready'}</td>"
        f"<td>{html.escape(r.zip_name or 'none')}</td></tr>"
        for r in results)
    parts = [_section(r) for r in results]
    if sample:
        parts += ['<section id="csv-sample">', "<h2>CSV sample run</h2>",
                  _step(sample.step)]
        if sample.report:
            parts += ["<h3>output/report.txt</h3>", _block(sample.report),
                      "<h3>output/merged.csv</h3>", _block(sample.merged)]
        parts.append("</section>")
    body = "\n".join(parts)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>gigkit demo</title>
<style>
:root {{ color-scheme: light dark; }}
body {{ font-family: system-ui, sans-serif; line-height: 1.5; max-width: 52rem;
       margin: 0 auto; padding: 1rem; }}
pre {{ overflow-x: auto; padding: .75rem; border: 1px solid #8888; }}
table {{ border-collapse: collapse; }}
th, td {{ border: 1px solid #8888; padding: .25rem .75rem; text-align: left; }}
.ok {{ color: #2a8a3e; }}
.bad {{ color: #d0342c; }}
</style>
</head>
<body>
<h1>gigkit demo</h1>
<p>Every template, run on made-up data in a temporary folder. Nothing was sent.
The commands and their output are also in {TRANSCRIPT}.</p>
<table><tr><th>Template</th><th>Check</th><th>Zip</th></tr>{summary}</table>
{body}
</body>
</html>
"""


def demo(out):
    """Write the report and transcript into out. Return (ok, [paths written]).

    Existing files are never overwritten.
    """
    out = Path(out)
    report_path, transcript_path = out / REPORT, out / TRANSCRIPT
    out.mkdir(parents=True, exist_ok=True)
    for path in (report_path, transcript_path):
        if os.path.lexists(path):
            raise GigkitError(f"{path} already exists; not overwriting it")

    available = templates.discover()
    with tempfile.TemporaryDirectory(prefix="gigkit-demo-") as tmp:
        session = _Session(tmp)
        session.note("gigkit demo: made-up data, temporary GIGKIT_HOME, nothing sent")
        session.gigkit("templates")
        session.gigkit("quote", "script")
        results = [_order(session, template) for template in available.values()]
        sample = _sample(session) if SAMPLE_TEMPLATE in available else None
        session.gigkit("list")

    with open(report_path, "x", encoding="utf-8") as output:
        output.write(_report(results, sample))
    with open(transcript_path, "x", encoding="utf-8") as output:
        output.write("".join(session.lines))
    ok = all(r.ok for r in results) and sample is not None and sample.ok
    return ok, [report_path, transcript_path]
