#!/usr/bin/env python3
"""Check the built site: every link between its pages, heading anchor and picture must exist."""

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

OUT = Path(__file__).resolve().parent / "dist" / "site"


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.ids, self.problems = [], set(), []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                self.problems.append(f"two headings share the anchor #{attrs['id']}")
            self.ids.add(attrs["id"])
        for name in ("href", "src"):
            if attrs.get(name):
                self.links.append(attrs[name])
        self.links += [part.split()[0] for part in attrs.get("srcset", "").split(",") if part.strip()]
        if tag == "meta" and attrs.get("property") == "og:image":
            self.links.append(urlsplit(attrs["content"]).path)
        if tag == "img" and not attrs.get("alt"):
            self.problems.append(f"no description for {attrs.get('src')}")


def check(folder):
    """Return the problems found, and how many links were followed."""
    folder = Path(folder).resolve()
    pages = {}
    for file in sorted(folder.rglob("*.html")):
        pages[file] = Reader()
        pages[file].feed(file.read_text(encoding="utf-8"))
    problems, followed = [], 0
    if not pages:
        problems.append(f"no pages in {folder}")
    for file, page in pages.items():
        name = file.relative_to(folder)
        problems += [f"{name}: {problem}" for problem in page.problems]
        for link in page.links:
            parts = urlsplit(link)
            if parts.scheme:
                continue
            followed += 1
            base = folder if parts.path.startswith("/") else file.parent
            target = (base / unquote(parts.path).lstrip("/")).resolve() if parts.path else file
            if target.is_dir():
                target /= "index.html"
            if not target.is_relative_to(folder) or not target.is_file():
                problems.append(f"{name}: {link} does not exist")
            elif parts.fragment and unquote(parts.fragment) not in pages[target].ids:
                problems.append(f"{name}: {link} has no such heading")
    return problems, followed


if __name__ == "__main__":
    found, count = check(OUT)
    print(*found, sep="\n")
    print(f"{count} links and pictures checked, {len(found)} problems")
    sys.exit(bool(found))
