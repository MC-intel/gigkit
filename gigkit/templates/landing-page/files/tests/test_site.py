"""Check the page's structure, its local links and that it loads nothing from elsewhere."""

import re
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE = Path(__file__).resolve().parent.parent

# Attributes that make the browser load something, or send something, on its own.
RESOURCE_ATTRIBUTES = {"src", "srcset", "poster", "data", "action", "formaction",
                       "background"}
# <link> kinds that only name an address and load nothing.
ADDRESS_ONLY_LINKS = {"canonical", "alternate", "author", "license", "me"}
CSS_REFERENCE = re.compile(
    r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"'\s]*))\s*\)|@import\s+(?:"([^"]*)"|'([^']*)')""",
    re.IGNORECASE)


def css_references(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)
    return ["".join(group or "" for group in match.groups())
            for match in CSS_REFERENCE.finditer(css)]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.elements = []   # (tag, {attribute: value})
        self.resources = []  # addresses the browser loads
        self.links = []      # addresses the visitor may follow
        self.ids = []
        self.title = ""
        self._open = None    # "title" or "style" while inside one
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = {name: value or "" for name, value in attrs}
        self.elements.append((tag, attrs))
        if tag in ("title", "style"):
            self._open = tag
        if "id" in attrs:
            self.ids.append(attrs["id"])
        for name, value in attrs.items():
            # A form sends only when the visitor presses submit: email or an https form service.
            if (tag == "form" and name == "action"
                    and value.lower().startswith(("mailto:", "https://"))):
                self.links.append(value)
            elif name == "srcset":
                self.resources += [part.split()[0] for part in value.split(",")
                                   if part.strip()]
            elif name in RESOURCE_ATTRIBUTES:
                self.resources.append(value)
            elif name == "style":
                self.resources += css_references(value)
            elif name in ("href", "xlink:href"):
                if tag in ("a", "area"):
                    self.links.append(value)
                elif not (tag == "link"
                          and attrs.get("rel", "").lower() in ADDRESS_ONLY_LINKS):
                    self.resources.append(value)
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "refresh":
            self.resources.append(attrs.get("content", "").partition("=")[2].strip(" '\""))

    def handle_endtag(self, tag):
        if tag == self._open:
            self._open = None

    def handle_data(self, data):
        if self._open == "title":
            self.title += data
        elif self._open == "style":
            self.resources += css_references(data)

    def attributes(self, wanted):
        return [attrs for tag, attrs in self.elements if tag == wanted]


def exists(site, path):
    """True if path is a file inside site, matching upper and lower case exactly."""
    try:
        parts = path.relative_to(site).parts
    except ValueError:
        return False
    current = site
    for part in parts:
        if not current.is_dir() or part not in (child.name for child in current.iterdir()):
            return False
        current = current / part
    return current.is_file()


def check_site(site):
    """Return a list of problems; an empty list means the site passed."""
    site = Path(site).resolve()
    problems = []
    pages = {path: Page(path.read_text(encoding="utf-8"))
             for path in sorted(site.rglob("*.html"))}
    if site / "index.html" not in pages:
        problems.append("index.html is missing")

    def check_reference(source, address, is_link):
        where = f"{source.relative_to(site)}: {address!r}"
        url = urlsplit(address.strip())
        if url.scheme == "data" and not is_link:
            return
        if url.scheme or url.netloc:
            if not is_link:
                problems.append(f"{where} loads from outside the site")
            elif url.scheme not in ("", "http", "https", "mailto", "tel"):
                problems.append(f"{where} is not a safe link")
            return
        if not url.path and not url.fragment:
            problems.append(f"{where} is an empty link")
            return
        if url.path.startswith("/"):
            problems.append(f"{where} must be a relative path")
            return
        target = source
        if url.path:
            target = (source.parent / unquote(url.path)).resolve()
            if not exists(site, target):
                problems.append(f"{where} does not exist")
                return
        fragment = unquote(url.fragment)
        if fragment and target in pages and fragment not in pages[target].ids:
            problems.append(f"{where} points to a missing id")

    for path, page in pages.items():
        name = path.relative_to(site)
        for address in page.links:
            check_reference(path, address, True)
        for address in page.resources:
            check_reference(path, address, False)

        if not any(attrs.get("lang") for attrs in page.attributes("html")):
            problems.append(f"{name}: <html> needs a lang attribute")
        if not page.title.strip():
            problems.append(f"{name}: needs a <title>")
        if not any("charset" in attrs for attrs in page.attributes("meta")):
            problems.append(f"{name}: needs <meta charset>")
        if not any(attrs.get("name") == "viewport"
                   and "width=device-width" in attrs.get("content", "")
                   for attrs in page.attributes("meta")):
            problems.append(f"{name}: needs a responsive viewport <meta>")
        for tag in ("main", "h1"):
            if len(page.attributes(tag)) != 1:
                problems.append(f"{name}: needs exactly one <{tag}>")
        levels = [int(tag[1]) for tag, _ in page.elements if re.fullmatch("h[1-6]", tag)]
        if any(level > previous + 1 for previous, level in zip([0] + levels, levels)):
            problems.append(f"{name}: heading levels must not skip")
        if any("alt" not in attrs for attrs in page.attributes("img")):
            problems.append(f"{name}: every <img> needs alt text (alt=\"\" if decorative)")
        if len(page.ids) != len(set(page.ids)):
            problems.append(f"{name}: ids must be unique")

    for path in sorted(site.rglob("*")):
        if path.suffix.lower() == ".css":
            references = css_references(path.read_text(encoding="utf-8"))
        elif path.suffix.lower() == ".svg":
            image = Page(path.read_text(encoding="utf-8"))
            references = image.resources + image.links
        else:
            continue
        for address in references:
            # "#name" in CSS or SVG points inside the image or page using it.
            if not address.startswith("#"):
                check_reference(path, address, False)
    return problems


class SiteTests(unittest.TestCase):
    def test_site(self):
        self.assertEqual(check_site(SITE), [])


class CheckerTests(unittest.TestCase):
    """Make sure the check above really notices problems."""

    PAGE = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width">'
            '<title>T</title></head><body><main><h1>H</h1>{}</main></body></html>')

    def check(self, body="", css=""):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "index.html").write_text(self.PAGE.format(body), encoding="utf-8")
            (site / "styles.css").write_text(css, encoding="utf-8")
            return check_site(site)

    def test_accepts_local_and_followed_links(self):
        self.assertEqual(self.check(
            '<a href="index.html">a</a><a href="https://example.com">b</a>'
            '<a href="mailto:someone@example.org">c</a><h2 id="x">d</h2><a href="#x">e</a>',
            "/* url(https://example.com/old.png) */"), [])

    def test_accepts_contact_form_destinations(self):
        for action in ("mailto:someone@example.org", "https://forms.example.org/f/1"):
            with self.subTest(action=action):
                self.assertEqual(self.check(f'<form action="{action}"></form>'), [])

    def test_page_has_a_labelled_contact_form(self):
        page = Page((SITE / "index.html").read_text(encoding="utf-8"))
        self.assertEqual(len(page.attributes("form")), 1)
        labelled = {attrs.get("for") for attrs in page.attributes("label")}
        fields = page.attributes("input") + page.attributes("textarea")
        self.assertTrue(fields)
        self.assertTrue(all(attrs.get("id") in labelled for attrs in fields))

    def test_reports_bad_pages(self):
        bodies = [
            '<img src="missing.png" alt="">',
            '<img src="https://example.com/a.png" alt="">',
            '<script src="//example.com/a.js"></script>',
            '<link rel="stylesheet" href="https://example.com/a.css">',
            '<img srcset="https://example.com/a.png 2x" alt="">',
            '<form action="http://example.com/send"></form>',
            '<form action="//example.com/send"></form>',
            '<button formaction="https://example.com/send">x</button>',
            '<style>@import "https://example.com/a.css";</style>',
            '<p style="background: url(missing.png)">x</p>',
            '<a href="missing.html">x</a>',
            '<a href="Index.html">x</a>',
            '<a href="/index.html">x</a>',
            '<a href="../index.html">x</a>',
            '<a href="#nowhere">x</a>',
            '<a href="#">x</a>',
            '<a href="javascript:void(0)">x</a>',
            '<img src="styles.css">',
            '<h3>skipped a level</h3>',
            '<h1>second</h1>',
            '<p id="a">x</p><p id="a">y</p>',
        ]
        for body in bodies:
            with self.subTest(body=body):
                self.assertNotEqual(self.check(body), [])

    def test_reports_bad_stylesheets(self):
        for css in ("a { background: url(https://example.com/a.png) }",
                    "@import url('//example.com/font.css');",
                    'a { background: url("missing.png") }'):
            with self.subTest(css=css):
                self.assertNotEqual(self.check(css=css), [])


if __name__ == "__main__":
    unittest.main()
