#!/usr/bin/env python3
"""Copy the plugin docs from the three Advanced repos into this site.

The source repos are the source of truth. For every plugin in
docs/.vitepress/suite.json this writes:

  docs/<id>/index.md            from README.md
  docs/<id>/changelog.md        from CHANGELOG.md
  docs/<id>/guide/<name>.md     from every docs/**/*.md (new and removed files follow)
  docs/<id>/images/             the images those pages show
  docs/public/synced/           banners and the home page's screenshots
  docs/.vitepress/generated/plugins.json    name, version, requires_hermes, page list
  docs/.vitepress/generated/upstream.json   the upstream commit of each repo

A link to another synced page becomes a site link. Any other link into a repo
becomes its GitHub URL.

  scripts/sync-docs.py --fetch main              clone upstream main, then sync
  scripts/sync-docs.py --fetch recorded --check  are the copies what the recorded commits produce?
  scripts/sync-docs.py --upstream DIR            use checkouts already in DIR/<repo name>

Exit codes: 0 synced or no drift, 1 drift found by --check, 2 setup error.
Only content counts as drift. An upstream commit that changes no docs is not
drift, so upstream.json moves only together with a content change.
"""
import argparse
import json
import posixpath
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "/hermes-advanced-docs/"  # same as base in docs/.vitepress/config.mjs
GENERATED = "docs/.vitepress/generated"
IMAGE_TYPES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".avif")
# HTML a guide may really use. Any other "<name" in prose is a placeholder such
# as <profile>, which the Vue compiler would read as an unclosed element.
HTML_TAGS = set("""a abbr b blockquote br code dd del details div dl dt em figcaption figure
h1 h2 h3 h4 h5 h6 hr i img ins kbd li mark ol p picture pre samp small source span strong sub
summary sup table tbody td tfoot th thead tr u ul video""".split())

FENCE = re.compile(r"^[ \t>]*(`{3,}|~{3,})")
CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`)((?:(?!\n[ \t]*\n).)+?)(?<!`)\1(?!`)", re.S)
MASK = re.compile("\x01(\\d+)\x01")
MD_IMAGE = re.compile(r"(!\[[^\]]*\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
MD_LINK = re.compile(r"(\]\()([^)\s]+)((?:\s+\"[^\"]*\")?\))")
MD_REFERENCE = re.compile(r"^([ ]{0,3}\[[^\]]+\]:\s*)(\S+)()", re.M)
HTML_SRC = re.compile(r"(<(?:img|source|video)\b[^>]*?\b(?:src|srcset)=[\"'])([^\"'\s]+)([\"'])", re.I)
HTML_HREF = re.compile(r"(<a\b[^>]*?\bhref=[\"'])([^\"'\s]+)([\"'])", re.I)
TAG_START = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9-]*)")
BANNER = re.compile(r"\A\s*(?:!\[[^\]]*\]\([^)]*catalog-banner\.png[^)]*\)"
                    r"|<(p|div|picture)\b[^>]*>\s*<img\b[^>]*catalog-banner\.png[^>]*>\s*</\1>"
                    r"|<img\b[^>]*catalog-banner\.png[^>]*>)[ \t]*\n")
DONE = "\x02"  # marks a target the image pass already rewrote


class SetupError(Exception):
    pass


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, text=True,
                          stdout=subprocess.PIPE).stdout.strip()


def load(path, default=None):
    return json.loads(path.read_text("utf-8")) if path.exists() else default


def fetch(repos, upstream, which, recorded):
    for repo in repos:
        target = upstream / repo.split("/")[1]
        ref = "main" if which == "main" else recorded.get(repo, "")
        if which == "recorded" and not re.fullmatch(r"[0-9a-f]{40}", ref):
            raise SetupError(f"no recorded commit for {repo}")
        if not (target / ".git").exists():
            target.mkdir(parents=True, exist_ok=True)
            git("init", "--quiet", cwd=target)
            git("remote", "add", "origin", f"https://github.com/{repo}.git", cwd=target)
        git("fetch", "--quiet", "--depth", "1", "origin", ref, cwd=target)
        git("checkout", "--quiet", "--force", "--detach", "FETCH_HEAD", cwd=target)


def read_manifest(path):
    """The top-level scalars this site needs; no YAML library required."""
    if not path.is_file():
        raise SetupError(f"{path.parent.name}: plugin.yaml is missing")
    found = dict(re.findall(r"^(name|label|version|requires_hermes):[ \t]*(.+?)[ \t]*$",
                            path.read_text("utf-8"), re.M))
    found = {k: re.sub(r"\s+#.*$", "", v).strip("\"'") for k, v in found.items()}
    for key in ("name", "version", "requires_hermes"):
        if not found.get(key):
            raise SetupError(f"{path.parent.name}: plugin.yaml has no {key}")
    return found


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def first_heading(text, fallback):
    match = re.search(r"^#[ \t]+(.+?)[ \t#]*$", text, re.M)
    return re.sub(r"[`*_]", "", match.group(1)) if match else fallback


class Site:
    """Builds every generated file in memory, so sync and --check cannot disagree."""

    def __init__(self, suite, upstream):
        self.plugins = suite["plugins"]
        self.upstream = upstream
        self.files = {}     # site path -> bytes
        self.warnings = []
        self.routes = {}    # (repo, upstream path) -> site path of the page
        self.pages = []

    def checkout(self, repo):
        return self.upstream / repo.split("/")[1]

    def upstream_file(self, repo, path):
        """A regular file inside the checkout, or None."""
        base = self.checkout(repo).resolve()
        full = (base / path).resolve()
        return full if full.is_file() and base in full.parents else None

    def build(self):
        listing = []
        for plugin in self.plugins:
            repo, root, pid = plugin["repo"], plugin["path"], plugin["id"]
            folder = self.checkout(repo) / root
            manifest = read_manifest(folder / "plugin.yaml")
            if manifest["name"] != pid:
                raise SetupError(f"{pid}: plugin.yaml is named {manifest['name']}")
            label = manifest.get("label", pid)
            entry = {"id": pid, "label": label, "version": manifest["version"],
                     "requires_hermes": manifest["requires_hermes"], "pages": [], "shots": []}

            def add(source, site, kind, title=None):
                rel = posixpath.normpath(posixpath.join(root, source))
                found = self.upstream_file(repo, rel)
                if not found:
                    raise SetupError(f"{repo}: {rel} is missing")
                if site in self.routes.values():
                    raise SetupError(f"{repo}: two files want the page {site}")
                text = found.read_text("utf-8").replace("\r\n", "\n")
                text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
                title = title or first_heading(text, Path(source).stem)
                self.routes[(repo, rel)] = site
                self.pages.append((plugin, label, repo, rel, site, kind, title, text))
                entry["pages"].append({"kind": kind, "title": title,
                                       "link": "/" + re.sub(r"(index)?\.md$", "", site)})

            add("README.md", f"{pid}/index.md", "guide", label)
            for path in sorted((folder / "docs").rglob("*.md")):
                rel = path.relative_to(folder / "docs")
                add(f"docs/{rel.as_posix()}", f"{pid}/guide/{slug(str(rel.with_suffix('')))}.md", "doc")
            add("CHANGELOG.md", f"{pid}/changelog.md", "changelog", f"{label} changelog")
            # GitHub shows a folder's README, so a link to the folder means the guide.
            self.routes[(repo, posixpath.normpath(root))] = f"{pid}/index.md"

            banner = self.upstream_file(repo, posixpath.normpath(posixpath.join(root, "assets/catalog-banner.png")))
            entry["banner"] = None
            if banner:
                entry["banner"] = f"/synced/{pid}-banner.png"
                self.files[f"docs/public{entry['banner']}"] = banner.read_bytes()
            for shot in plugin.get("shots", []):
                found = self.upstream_file(repo, shot["src"])
                if not found:
                    self.warnings.append(f"{repo}: home page screenshot {shot['src']} is gone, left out")
                    continue
                name = f"/synced/{pid}-{Path(shot['src']).name}"
                self.files[f"docs/public{name}"] = found.read_bytes()
                entry["shots"].append({"src": name, "alt": shot["alt"], "caption": shot["caption"]})
            listing.append(entry)

        # Pages render last, once every route is known.
        for page in self.pages:
            self.render(*page)
        self.files[f"{GENERATED}/plugins.json"] = (
            json.dumps(listing, indent=2, ensure_ascii=False) + "\n").encode()
        return self.files

    def render(self, plugin, label, repo, rel, site, kind, title, text):
        if kind == "guide":
            text = BANNER.sub("", text, count=1)  # the page header already shows it
        if kind == "changelog":
            text = re.sub(r"\A\s*# .*\n", f"# {title}\n", text, count=1)
        head = {"title": title, "plugin": plugin["id"], "kind": kind,
                "source": f"https://github.com/{repo}/blob/main/{rel}"}
        front = "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in head.items())
        note = f"<!-- Generated by scripts/sync-docs.py from {repo}/{rel}. Edit it there. -->"
        body = self.transform(text, plugin["id"], repo, rel, site)
        self.files[f"docs/{site}"] = f"---\n{front}---\n\n{note}\n\n{body.strip()}\n".encode()

    def transform(self, text, pid, repo, rel, site):
        here = posixpath.dirname(rel)
        masked = []

        def mask(value):
            masked.append(value)
            return f"\x01{len(masked) - 1}\x01"

        text = mask_fences(text, mask)
        text = CODE_SPAN.sub(lambda m: mask(m.group(0)), text)

        def image(match):
            target = self.locate(match.group(2), repo, here)
            if target:
                owner, path, _ = target
                found = self.upstream_file(owner, path)
                if found and found.suffix.lower() in IMAGE_TYPES:
                    name = path.replace("/", "-")
                    self.files[f"docs/{pid}/images/{name}"] = found.read_bytes()
                    up = "../" if site.count("/") > 1 else "./"
                    return f"{match.group(1)}{DONE}{up}images/{name}{match.group(3)}"
                self.warnings.append(f"{repo}/{rel}: image {match.group(2)} not found")
                return (f"{match.group(1)}{DONE}https://raw.githubusercontent.com/"
                        f"{owner}/main/{path}{match.group(3)}")
            return match.group(0)

        def link(match):
            if match.group(2).startswith(DONE):
                return match.group(0)
            return match.group(1) + self.link(match.group(2), repo, here) + match.group(3)

        for pattern in (MD_IMAGE, HTML_SRC):
            text = pattern.sub(image, text)
        for pattern in (MD_LINK, MD_REFERENCE):
            text = pattern.sub(link, text)
        # VitePress resolves Markdown links but leaves raw HTML alone, so write the final URL.
        text = HTML_HREF.sub(lambda m: re.sub(r'(["\'])/([^"\'#]*?)(?:index)?\.md(?=["\'#])',
                                              rf"\1{BASE}\2", link(m)), text)
        text = TAG_START.sub(escape_tag, text)
        text = text.replace("{{", "&#123;&#123;").replace("}}", "&#125;&#125;").replace(DONE, "")
        while MASK.search(text):
            text = MASK.sub(lambda m: masked[int(m.group(1))], text)
        return text

    def locate(self, target, repo, here):
        """(repo, path, anchor) for a target inside one of the three repos, else None."""
        target, _, anchor = target.partition("#")
        for known in {p["repo"] for p in self.plugins}:
            match = re.match(rf"https://(?:github\.com/{known}/(?:blob|tree|raw)/main"
                             rf"|raw\.githubusercontent\.com/{known}/main)(?:/|$)(.*)", target)
            if match:
                return known, posixpath.normpath(match.group(1) or "."), anchor
        if not target or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:|//", target):
            return None
        path = target.lstrip("/") if target.startswith("/") else posixpath.join(here, target)
        path = posixpath.normpath(path)
        return None if path.startswith("..") else (repo, path, anchor)

    def link(self, target, repo, here):
        found = self.locate(target, repo, here)
        if not found:
            return target
        owner, path, anchor = found
        suffix = f"#{anchor}" if anchor else ""
        if (owner, path) in self.routes:
            return "/" + self.routes[(owner, path)] + suffix
        if target.startswith("https:"):
            return target
        full = self.checkout(owner) / path
        if not full.exists():
            self.warnings.append(f"{repo}: link target {path} not found")
        kind = "tree" if full.is_dir() else "blob"
        return f"https://github.com/{owner}/{kind}/main/{'' if path == '.' else path}{suffix}"


def mask_fences(text, mask):
    out, block, fence = [], [], None
    for line in text.splitlines(keepends=True):
        match = FENCE.match(line)
        if fence:
            block.append(line)
            if match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence) \
                    and not line[match.end():].strip():
                out.append(mask("".join(block)))
                block, fence = [], None
        elif match:
            fence, block = match.group(1), [line]
        else:
            out.append(line)
    if block:
        out.append(mask("".join(block)))
    return "".join(out)


def escape_tag(match):
    name = match.group(2).lower()
    rest = match.string[match.end():match.end() + 1]
    if name in HTML_TAGS or (name in ("http", "https", "mailto") and rest == ":"):
        return match.group(0)
    return "&lt;" + match.group(1) + match.group(2)


def on_disk(site, ids):
    """Every file under the generated folders."""
    roots = [f"docs/{i}" for i in ids] + ["docs/public/synced"]
    found = [p for r in roots for p in (site / r).rglob("*") if p.is_file()]
    found.append(site / GENERATED / "plugins.json")
    return {p.relative_to(site).as_posix(): p.read_bytes() for p in found if p.exists()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--upstream", type=Path, default=ROOT / ".upstream")
    parser.add_argument("--fetch", choices=["main", "recorded"])
    parser.add_argument("--check", action="store_true", help="report drift, change nothing")
    parser.add_argument("--site", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    site = args.site
    suite = load(site / "docs/.vitepress/suite.json")
    lock = site / GENERATED / "upstream.json"
    repos = list(dict.fromkeys(p["repo"] for p in suite["plugins"]))
    try:
        if args.fetch:
            fetch(repos, args.upstream, args.fetch, load(lock, {}))
        builder = Site(suite, args.upstream)
        wanted = builder.build()
        shas = {r: git("rev-parse", "HEAD", cwd=builder.checkout(r)) for r in repos}
    except (SetupError, subprocess.CalledProcessError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2

    known = {p["id"] for p in suite["plugins"]}
    known |= {p["id"] for p in load(site / GENERATED / "plugins.json", [])}
    current = on_disk(site, sorted(known))
    events = [f"ADDED: {p}" for p in wanted if p not in current]
    events += [f"CHANGED: {p}" for p in wanted if p in current and current[p] != wanted[p]]
    events += [f"REMOVED: {p}" for p in current if p not in wanted]
    for line in sorted(events):
        print(line)
    for line in dict.fromkeys(builder.warnings):
        print(f"WARNING: {line}")
    if not events and lock.exists():
        print("NO DRIFT: the site matches upstream.")
        return 0
    if args.check:
        print(f"DRIFT: {len(events)} file(s) differ.")
        return 1
    for path, data in wanted.items():
        if current.get(path) != data:
            (site / path).parent.mkdir(parents=True, exist_ok=True)
            (site / path).write_bytes(data)
    for path in current:
        if path not in wanted:
            (site / path).unlink()
    lock.write_text(json.dumps(shas, indent=2) + "\n", "utf-8")
    for repo, sha in shas.items():
        print(f"UPSTREAM: {repo}@{sha}")
    print(f"SYNCED: {len(events)} file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
