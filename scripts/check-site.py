#!/usr/bin/env python3
"""Check the built site: every internal link and image exists. Run after npm run docs:build.

A missing page or file fails. A missing #anchor only warns, because it comes
from a README and should not hold back a sync.
"""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag, urljoin

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "docs/.vitepress/dist"
BASE = "/hermes-advanced-docs/"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.targets = set(), []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        for key in ("href", "src"):
            if attrs.get(key):
                self.targets.append(attrs[key])


def main():
    pages = {p: Page(p.read_text("utf-8")) for p in DIST.rglob("*.html")}
    if len(pages) < 3:
        print("ERROR: no built site found", file=sys.stderr)
        return 2
    errors, warnings = set(), set()
    for path, page in pages.items():
        here = BASE + path.relative_to(DIST).as_posix().removesuffix("index.html").removesuffix(".html")
        for target in page.targets:
            url, anchor = urldefrag(urljoin("https://site" + here, target))
            if not url.startswith("https://site/"):
                continue
            route = unquote(url.removeprefix("https://site"))
            if not route.startswith(BASE):
                errors.add(f"{here}: {target} is outside the site")
                continue
            file = DIST / route.removeprefix(BASE)
            options = [file / "index.html"] if route.endswith("/") else [file, file.with_name(file.name + ".html")]
            found = next((f for f in options if f.is_file()), None)
            if not found:
                errors.add(f"{here}: {target} does not exist")
            elif anchor and found in pages and unquote(anchor) not in pages[found].ids:
                warnings.add(f"{here}: {target} has no such heading")
    for line in sorted(warnings):
        print("WARNING:", line)
    for line in sorted(errors):
        print("ERROR:", line)
    print(f"Checked {len(pages)} pages: {len(errors)} broken, {len(warnings)} missing anchors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
