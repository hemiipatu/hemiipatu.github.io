#!/usr/bin/env python3
"""Build the site into dist/site from site.toml and the documentation in each project's repository."""

import argparse
import datetime
import functools
import hashlib
import http.server
import io
import json
import os
import posixpath
import re
import shutil
import sys
import tarfile
import tomllib
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import jinja2
from markdown_it import MarkdownIt
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist" / "site"
STEP = re.compile(r"^Step \d+:\s*")
ISSUE = re.compile(r"^Issue \d+:\s*")
CHECK = re.compile(r"^Check \d+:\s*")
MARKER = re.compile(r"^<!-- (keyboard|columns|/columns) -->\n", re.MULTILINE)
SHELLS = {"powershell", "bash", "sh"}
SMALL = 800  # width of the smaller copy of a picture, for phones and thumbnails


class BuildError(Exception):
    """Something in the text or settings that has to be fixed before publishing."""


# ---- Reading a project's files ----


class LocalFiles:
    """A project's files from a folder on this PC."""

    def __init__(self, folder):
        self.folder = Path(folder).resolve()

    def has(self, path):
        return (self.folder / path).is_file()

    def read(self, path):
        file = (self.folder / path).resolve()
        if not file.is_relative_to(self.folder) or not file.is_file():
            raise BuildError(f"{path} is not in {self.folder}")
        return file.read_bytes()


class GitHubFiles:
    """A project's files from GitHub, read from the branch's archive without unpacking it to disk."""

    def __init__(self, owner, repo, branch):
        url = f"https://codeload.github.com/{owner}/{repo}/tar.gz/refs/heads/{branch}"
        with urllib.request.urlopen(url, timeout=60) as reply:
            data = io.BytesIO(reply.read())
        self.name = f"{owner}/{repo}"
        self.files = {}
        with tarfile.open(fileobj=data) as archive:
            for member in archive:
                path = member.name.partition("/")[2]
                if member.isfile() and (path == "README.md" or path.startswith("docs/")):
                    self.files[path] = archive.extractfile(member).read()

    def has(self, path):
        return path in self.files

    def read(self, path):
        if path not in self.files:
            raise BuildError(f"{path} is not in {self.name}")
        return self.files[path]


def latest_release(owner, repo):
    """The project's latest release as GitHub describes it, or None before its first one."""
    request = urllib.request.Request(f"https://api.github.com/repos/{owner}/{repo}/releases/latest", headers={"Accept": "application/vnd.github+json"})
    # Optional: it only raises GitHub's limit on requests, which build machines share.
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(request, timeout=60) as reply:
            return json.load(reply)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        if error.code in (403, 429):
            raise BuildError("GitHub's hourly limit on requests is used up. Try again later, or put an access token in GITHUB_TOKEN.") from error
        raise


def release_details(found, section, github):
    """What the site shows of a release: its version, date and downloads."""
    if not found:
        return None
    wanted, label = section.get("download_name", r"\.zip$"), section.get("download_label", "Download")
    files = []
    for asset in found["assets"]:
        if match := re.search(wanted, asset["name"]):
            if not asset["browser_download_url"].startswith(f"{github}/releases/download/"):
                raise BuildError(f"{asset['name']} is not one of the repository's own downloads")
            order = [int(n) for n in re.findall(r"\d+", match[0])]
            files.append((order, {"label": label.format(*match.groups()), "url": asset["browser_download_url"], "size": f"{max(1, round(asset['size'] / 1000)):,} KB"}))
    if not files:
        raise BuildError(f"{section['repo']} {found['tag_name']} has no file to download that matches {wanted}")
    day = datetime.date.fromisoformat(found["published_at"][:10])
    return {
        "version": found["tag_name"].removeprefix("v"), "date": f"{day.day} {day:%B %Y}", "notes": f"{github}/releases/latest",
        "files": [file for _, file in sorted(files, key=lambda item: item[0], reverse=True)],
    }


# ---- Donations ----

# Where each link has to lead, so that a typing mistake cannot send someone's money elsewhere.
DONATE = {
    "paypal": ("PayPal", r"https://(www\.)?paypal\.(me/[\w.-]+|com/(paypalme/[\w.-]+|donate/?\?hosted_button_id=\w+))"),
    "revolut": ("Revolut", r"https://revolut\.me/[\w.-]+"),
}


def donation_links(chosen):
    links = []
    for key, url in chosen.items():
        if key not in DONATE:
            raise BuildError(f"site.toml has a donation link the site does not know: {key}")
        name, pattern = DONATE[key]
        if url and not re.fullmatch(pattern, url):
            raise BuildError(f"{url} is not a {name} link")
        if url:
            links.append((name, url))
    return links


# ---- Pictures ----


def img(picture, sizes, prefix="", lazy=True, theme=""):
    """An <img> that lets the browser pick the smaller copy where that is enough."""
    name, width, height, alt = picture
    full = f"{prefix}images/{name}.webp"
    small = f' srcset="{escape(prefix)}images/{escape(name)}-{SMALL}.webp {SMALL}w, {escape(full)} {width}w" sizes="{sizes}"' if width > SMALL * 1.2 else ""
    return (f'<img{f" class={chr(34)}{theme}{chr(34)}" if theme else ""} src="{escape(full)}"{small} width="{width}" height="{height}" alt="{escape(alt)}"'
            + (' loading="lazy"' if lazy else "") + ">")


def themed(pictures, sizes, prefix="", lazy=True):
    """A picture, or its light and dark versions. The page shows, and loads, only the one that matches it."""
    if len(pictures) == 1:
        return img(pictures["main"], sizes, prefix, lazy)
    return "".join(img(pictures[theme], sizes, prefix, True, f"on-{theme}") for theme in ("light", "dark"))


def shot(pictures, sizes, prefix="", lazy=True):
    """A project's main picture."""
    return f'<span class="shot">{themed(pictures, sizes, prefix, lazy)}</span>'


def save_picture(data, folder, name):
    """Write a picture as WebP: one exactly like the original, and a smaller one if it is wide."""
    with Image.open(io.BytesIO(data)) as picture:
        picture.save(folder / f"{name}.webp", lossless=True, method=4)
        if picture.width > SMALL * 1.2:
            small = picture.convert("RGBA" if picture.has_transparency_data else "RGB")
            small.resize((SMALL, round(picture.height * SMALL / picture.width)), Image.Resampling.LANCZOS).save(folder / f"{name}-{SMALL}.webp", quality=90, method=5)


# ---- Search ----


class Sections(HTMLParser):
    """A page's text, divided at its headings."""

    def __init__(self, title):
        super().__init__()
        self.found, self.heading, self.skipping = [["", title, []]], None, 0

    def handle_starttag(self, tag, attrs):
        name = dict(attrs).get("id")
        if tag in ("h2", "h3", "h4", "details") and name:
            self.found.append([name, "", []])
        if tag in ("h2", "h3", "h4", "summary"):
            self.heading = tag
        elif tag == "button":
            self.skipping += 1
        self.found[-1][2].append(" ")

    def handle_endtag(self, tag):
        if tag == self.heading:
            self.heading = None
        elif tag == "button":
            self.skipping -= 1
        self.found[-1][2].append(" ")

    def handle_data(self, data):
        if self.heading:
            self.found[-1][1] += data
        elif not self.skipping:
            self.found[-1][2].append(data)


def search_entries(html, url, project, title):
    """Where each part of a page is, what it is called and what it says."""
    reader = Sections(title)
    reader.feed(html)
    reader.close()
    entries = []
    for anchor, heading, text in reader.found:
        words = re.sub(r"\s+([.,:;)])", r"\1", " ".join("".join(text).split()))
        if words or anchor:
            entries.append([url + (f"#{anchor}" if anchor else ""), project, title, " ".join(heading.split()), words])
    return entries


# ---- Markdown ----


def github_slug(text):
    """The anchor GitHub gives a heading, for links written to work there."""
    return re.sub(r"[^\w\- ]", "", text.strip().lower()).replace(" ", "-")


def plain(text):
    """A heading without its emoji or number."""
    text = re.sub(r"^[^\w\[(\"'“‘`]+", "", text)
    for prefix in (STEP, ISSUE, CHECK):
        text = prefix.sub("", text)
    return text


def plain_text(token):
    """What a piece of Markdown says, without its formatting."""
    return "".join(child.content for child in token.children)


def slug(text):
    return github_slug(plain(text)).strip("-")


def front_matter(text):
    text = text.replace("\r\n", "\n").lstrip("\ufeff")
    if not text.startswith("---\n"):
        return {}, text
    head, _, body = text[4:].partition("\n---\n")
    return dict(line.split(": ", 1) for line in head.splitlines() if line.strip()), body


HEADING = re.compile(r"^(#{1,6}) (.+?)\s*$")


def lines_with_headings(text):
    """Each line with its heading's level and text, or 0 and nothing, ignoring code blocks."""
    fenced = False
    for line in text.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        match = None if fenced else HEADING.match(line)
        yield (line, len(match[1]), match[2]) if match else (line, 0, "")


def shift(text, levels):
    """Move every heading up by this many levels."""
    return "".join(line[levels:] if level else line for line, level, _ in lines_with_headings(text))


class Part:
    """A Markdown file, or some of its sections, on a page."""

    def __init__(self, spec, files):
        self.source = spec["source"]
        self.meta, self.whole = front_matter(files.read(self.source).decode("utf-8"))
        self.every = {github_slug(name) for _, level, name in lines_with_headings(self.whole) if level}
        wanted = spec.get("sections")
        if wanted:
            found = [self.section(name) for name in wanted]
            self.text = "".join(text for _, text in found)
            # One section on its own takes the page's title, so its own headings move up.
            self.lead = github_slug(found[0][0]) if len(found) == 1 and spec.get("alone", True) else None
            if self.lead is not None:
                self.text = shift(self.text.partition("\n")[2], 1)
        else:
            self.lead = None
            self.text = "".join(line for line, level, _ in lines_with_headings(self.whole) if level != 1)
            for name in spec.get("skip", []):
                self.text = self.text.replace(self.section(name)[1], "")
        for name in spec.get("skip_pictures", []):
            self.text, found = re.subn(rf"^!\[[^\n]*\]\([^)\n]*/{re.escape(name)}\.png[^\n]*\)\n+", "", self.text, flags=re.MULTILINE)
            if not found:
                raise BuildError(f"{self.source} has no picture called {name}")
        self.text = re.sub(r"^(More problems and answers:|\*\*Last Updated:\*\*).*\n?", "", self.text, flags=re.MULTILINE)

    def section(self, name):
        """A heading and the text under it, moved so that the heading is a second-level one."""
        raw, depth, lines = "", 0, []
        for line, level, title in lines_with_headings(self.whole):
            if depth and level and level <= depth:
                break
            if not depth and level > 1 and plain(title) == name:
                raw, depth = title, level
            if depth:
                lines.append(line)
        if not depth:
            raise BuildError(f"{self.source} has no section called {name}")
        return raw, shift("".join(lines), depth - 2)

    def headings(self):
        return [name for _, level, name in lines_with_headings(self.text) if level]


class Page:
    """One page of a project's section."""

    def __init__(self, spec, section, files):
        self.spec, self.section, self.files = spec, section, files
        self.parts = [Part(part, files) for part in spec.get("parts", [spec])]
        self.source = self.parts[0].source
        meta = self.parts[0].meta
        self.title = spec.get("title") or meta.get("title")
        self.description = spec.get("description") or meta.get("description")
        if not (self.title and self.description):
            raise BuildError(f"{self.source} needs a title and a description")
        headings = [plain(name) for part in self.parts for name in part.headings()]
        for name in spec.get("rename", {}):
            if name not in headings:
                raise BuildError(f"{self.source} has no heading called {name} to rename")
        self.rename = {**section.get("rename", {}), **spec.get("rename", {})}
        self.first = None  # the first picture, which the front page shows too
        self.md = MarkdownIt("commonmark", {"html": False, "typographer": True}).enable(["table", "smartquotes"])
        self.md.options["quotes"] = "“”‘’"

    def anchors(self, path):
        """GitHub's anchor for each heading taken from a file, and the one used here."""
        found = {}
        for part in self.parts:
            if part.source == path:
                if part.lead is not None:
                    found[part.lead] = "content"
                found |= {github_slug(name): slug(name) for name in part.headings()}
        return found

    def link(self, href):
        """Point a link written for GitHub at the page here, or at GitHub if it is not on the site."""
        parts = urlsplit(href)
        if parts.scheme in ("http", "https"):
            return href
        if parts.scheme:
            raise BuildError(f"{self.source} has a link the site does not allow: {href}")
        path = posixpath.normpath(posixpath.join(posixpath.dirname(self.source), parts.path)) if parts.path else self.source
        if path.startswith(".."):
            raise BuildError(f"{self.source} links outside its repository: {href}")
        fragment = unquote(parts.fragment).replace("\ufe0f", "")
        github = f"{self.section['github']}/blob/{self.section['branch']}/{path}" + (f"#{parts.fragment}" if parts.fragment else "")
        pages = [page for page in self.section["built"] if any(part.source == path for part in page.parts)]
        if not pages:
            return github
        if not fragment:
            # A README is spread over several pages, so a link to all of it goes to GitHub.
            return github if path == "README.md" else f"{pages[0].spec['slug']}.html"
        for page in pages:
            if anchor := page.anchors(path).get(fragment):
                here = "" if page is self else f"{page.spec['slug']}.html"
                return here if here and anchor == "content" else f"{here}#{anchor}"
        if any(fragment in part.every for page in pages for part in page.parts if part.source == path):
            return github
        raise BuildError(f"{self.source} links to a heading that does not exist: {href}")

    def image(self, path, name):
        data = self.files.read(path)
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise BuildError(f"{path} is not a PNG picture")
        if self.section["images"].setdefault(name, path) != path:
            raise BuildError(f"{path} and {self.section['images'][name]} would have the same address")
        return name, int.from_bytes(data[16:20]), int.from_bytes(data[20:24])

    def pictures(self, src, alt):
        """The picture, and its other version when docs/images/dark or docs/images/light has one of the same name."""
        path = posixpath.normpath(posixpath.join(posixpath.dirname(self.source), src))
        name = posixpath.basename(path).rpartition(".")[0]
        main = (*self.image(path, name), alt)
        for theme, own in (("dark", "light"), ("light", "dark")):
            other = path.replace("docs/images/", f"docs/images/{theme}/", 1)
            if other != path and self.files.has(other):
                return {own: main, theme: (*self.image(other, f"{name}.{theme}"), alt)}
        return {"main": main}

    def inline(self, token):
        for child in token.children:
            if child.type == "link_open":
                child.attrs["href"] = self.link(child.attrs["href"])
        return self.md.renderer.render([token], self.md.options, {})

    def figure(self, src, alt, caption="", hero=False, sizes="(max-width: 900px) 100vw, 55rem"):
        pictures = self.pictures(src, alt)
        self.first = self.first or pictures
        picture = shot(pictures, "(max-width: 1200px) 100vw, 72rem", lazy=False) if hero else themed(pictures, sizes)
        full = next(iter(pictures.values()))[0]
        note = f"<figcaption>{escape(caption)}</figcaption>" if caption else ""
        return f'<figure{" class=" + chr(34) + "hero" + chr(34) if hero else ""}><a href="images/{escape(full)}.webp" aria-label="Enlarge: {escape(alt)}">{picture}</a>{note}</figure>'

    def html(self):
        self.toc = []
        out = []
        for part in self.parts:
            self.source = part.source
            out.append(self.part_html(part))
        return "".join(out)

    def part_html(self, part):
        rows = []

        def row(match):
            pictures = []
            for tag in re.findall(r"<img [^>]*>", match[0]):
                attrs = dict(re.findall(r'(\w+)="([^"]*)"', tag))
                pictures.append(self.figure(attrs["src"], unescape(attrs.get("alt", "")), sizes="16rem"))
            rows.append(f'<div class="phones">{"".join(pictures)}</div>')
            return f"@@row{len(rows) - 1}@@\n"

        # A row of phone screenshots: the only HTML the documentation uses.
        text = re.sub(r"^<p>\n(?:<img [^>]*>\n)+</p>\n", row, part.text, flags=re.MULTILINE)
        text = MARKER.sub(lambda m: f"\n@@{m[1]}@@\n\n", text)
        out, closing = [], None
        tokens = self.md.parse(text)
        # The guides' lists and notes start with tick boxes and emoji, which only make sense on GitHub.
        for token in tokens:
            if token.type == "inline" and token.children and token.children[0].type == "text":
                token.children[0].content = re.sub(r"^(\[[ x]\]|[✅❌➖⚠ℹ📘🔄]\ufe0f?)\s*", "", token.children[0].content)

        def close():
            nonlocal closing
            if closing:
                out.append(closing)
                closing = None

        position = 0
        in_steps = in_columns = False
        while position < len(tokens):
            token = tokens[position]
            if token.type == "heading_open":
                raw, level = tokens[position + 1].content, token.tag
                body = tokens[position + 1]
                first = body.children[0]
                if first.type == "text":
                    first.content = plain(first.content)
                title, name = self.inline(body), slug(raw)
                title = escape(self.rename.get(plain(raw), "")) or title
                close()
                if in_steps and not STEP.match(raw):
                    out.append("</ol>")
                    in_steps = False
                if STEP.match(raw):
                    if not in_steps:
                        out.append('<ol class="steps">')
                        in_steps = True
                    out.append(f'<li><h3 id="{name}">{title}</h3>')
                    closing = "</li>"
                elif ISSUE.match(raw) or (self.spec.get("fold") and level == "h2"):
                    out.append(f'<details id="{name}"><summary>{title}</summary><div>')
                    closing = "</div></details>"
                elif level == "h3" and in_columns:
                    # Without a heading above them, these come straight after the page's title.
                    level = "h3" if self.toc else "h2"
                    out.append(f'<div><{level} id="{name}">{title}</{level}>')
                    closing = "</div>"
                else:
                    if level == "h2":
                        self.toc.append((name, title))
                    out.append(f'<{level} id="{name}">{title}</{level}>')
                position += 3
                continue
            if token.type == "hr":
                position += 1
                continue
            if token.type == "fence":
                code = escape(token.content.rstrip("\n"))
                if token.info.strip() in SHELLS:
                    out.append(f'<div class="cmd"><pre>{code}</pre><button type="button">Copy</button></div>')
                else:
                    out.append(f'<div class="cmd"><pre>{code}</pre></div>')
                position += 1
                continue
            if token.type == "paragraph_open":
                body = tokens[position + 1]
                if body.content in ("@@keyboard@@", "@@columns@@", "@@/columns@@"):
                    close()
                    if body.content == "@@keyboard@@":
                        out.append(body.content)
                    else:
                        in_columns = body.content == "@@columns@@"
                        out.append('<section class="two">' if in_columns else "</section>")
                    position += 3
                    continue
                if match := re.fullmatch(r"@@row(\d+)@@", body.content):
                    out.append(rows[int(match[1])])
                    position += 3
                    continue
                if len(body.children) == 1 and body.children[0].type == "image":
                    picture = body.children[0]
                    hero = self.spec["slug"] == "index" and not any("<figure" in piece or piece == "@@keyboard@@" for piece in out)
                    out.append(self.figure(picture.attrs["src"], picture.content, picture.attrs.get("title", ""), hero))
                    position += 3
                    continue
                if any(child.type == "image" for child in body.children):
                    raise BuildError(f"{self.source}: put each picture in a paragraph of its own")
                # A paragraph that starts with a bold link is a row of actions, the bold one a button.
                kinds = [child.type for child in body.children if child.type != "text" or child.content]
                if kinds[:2] == ["strong_open", "link_open"]:
                    row = self.inline(body)
                    row = re.sub(r"<strong><a ([^>]*)>(.*?)</a></strong>", r'<a class="btn" \1>\2</a>', row)
                    out.append(f'<p class="actions">{row}</p>')
                    position += 3
                    continue
            if token.type == "inline":
                out.append(self.inline(token))
            elif token.type == "table_open":
                cells = tokens[position:next(n for n in range(position, len(tokens)) if tokens[n].type == "thead_close")]
                columns = ", ".join(plain_text(cell) for cell in cells if cell.type == "inline")
                out.append(f'<div class="scroll" tabindex="0" role="region" aria-label="Table: {escape(columns)}"><table>')
            elif token.type == "table_close":
                out.append("</table></div>")
            else:
                out.append(self.md.renderer.render([token], self.md.options, {}))
            position += 1
        close()
        if in_steps:
            out.append("</ol>")
        if in_columns:
            raise BuildError(f"{self.source} has a columns marker without its end")
        return "".join(out)


# ---- Building ----


def build(settings, sources, out, releases=lambda repo: None):
    """Write the site. sources gives each repository's files and releases its latest release, by repository name."""
    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(ROOT / "templates"), autoescape=True, undefined=jinja2.StrictUndefined,
        trim_blocks=True, lstrip_blocks=True,
    )
    env.globals["shot"] = shot
    # A changed style or script gets a new address, so a browser never pairs a new page with an old one.
    env.globals["asset"] = lambda name: f"assets/{name}?v={hashlib.sha256((ROOT / 'assets' / name).read_bytes()).hexdigest()[:8]}"
    env.globals["donate"] = donation_links(settings.get("donate", {}))
    owner = settings["owner"]
    addresses, search, pictures = [], [], []
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(ROOT / "assets", out / "assets")

    # The logo is part of the page rather than a picture, so that its two halves can move.
    logo = (ROOT / "assets" / "brand" / "logo-dark.svg").read_text(encoding="utf-8")
    logo = re.sub(r'(<path fill="[^"]+" d="[^"Z]+Z)(M[^"]+"/>)', lambda m: f'{m[1]}"/>{m[1].partition(" d=")[0]} d="{m[2]}', logo, count=1)

    def write(path, template, **values):
        file = out / path
        file.parent.mkdir(parents=True, exist_ok=True)
        up = "../" * path.count("/")
        address = settings["url"] + re.sub(r"index\.html$", "", path)
        if path != "404.html":
            addresses.append(address)
        page = env.get_template(template).render(site=settings, logo=logo, up=values.pop("up", up), address=address, **values)
        file.write_text(page, encoding="utf-8", newline="\n")

    write("404.html", "404.html", up="/", heading="Page not found", description="This page does not exist.")
    for name, section in settings.get("sections", {}).items():
        files = sources(section["repo"], section["branch"])
        section["github"] = f"https://github.com/{owner}/{section['repo']}"
        section["release"] = release_details(releases(section["repo"]), section, section["github"])
        section["images"] = {}
        section["colour"] = next(p["colour"] for g in settings["groups"] for p in g["projects"] if p.get("section") == name)
        section["rename"] = settings.get("rename", {})
        section["built"] = [Page(spec, section, files) for spec in section["pages"]]
        for page, following in zip(section["built"], [*section["pages"][1:], None], strict=True):
            before, keyboard, after = page.html().partition("@@keyboard@@")
            picture = ""
            if not keyboard and '<figure class="hero">' in before:
                before, figure, rest = before.partition('<figure class="hero">')
                inside, end, after = rest.partition("</figure>")
                picture = figure + inside + end
            path = f"{name}/{page.spec['slug']}.html"
            first = more = ""
            if page.spec["slug"] == "index" and (links := re.search(r'<p class="actions">(<a class="btn".*?</a>)(.*?)</p>', before)):
                first, more = links.groups()
                before = before.replace(links[0], "")
            about = {
                "@context": "https://schema.org", "@type": "SoftwareApplication", "name": section["repo"], "description": page.description,
                "url": f"{settings['url']}{name}/", "applicationCategory": "UtilitiesApplication", "isAccessibleForFree": True,
                "offers": {"@type": "Offer", "price": "0", "priceCurrency": "GBP"}, "author": {"@type": "Person", "name": owner, "url": f"https://github.com/{owner}"},
            }
            if section.get("system"):
                about["operatingSystem"] = section["system"]
            if section["release"]:
                about |= {"softwareVersion": section["release"]["version"], "downloadUrl": section["release"]["notes"]}
            search += search_entries(before + picture + after, path, section["repo"], page.title)
            write(
                path, "overview.html" if page.spec["slug"] == "index" else "page.html",
                heading=page.title, description=page.description, section=section, section_name=name, current=page.spec["slug"],
                toc=page.toc, body=before, picture=picture, keys=bool(keyboard), after=after, following=following, about=about, first=first, more=more,
            )
        for file, path in section["images"].items():
            (out / name / "images").mkdir(exist_ok=True)
            pictures.append((files.read(path), out / name / "images", file))
    with ThreadPoolExecutor() as pool:
        list(pool.map(lambda job: save_picture(*job), pictures))
    write("index.html", "home.html", heading=settings["title"], description=f"{settings['intro']} {settings['title']}.")
    for group in settings["groups"]:
        for project in group["projects"]:
            url = f"{project['section']}/index.html" if "section" in project else f"https://github.com/{owner}/{project['repo']}"
            search.append([url, project["repo"], project["repo"], project["repo"], project["text"]])
    (out / "search.json").write_text(json.dumps(search, ensure_ascii=False, separators=(",", ":")), encoding="utf-8", newline="\n")
    places = "".join(f"<url><loc>{escape(address)}</loc></url>" for address in sorted(addresses))
    (out / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{places}</urlset>\n', encoding="utf-8", newline="\n")
    (out / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {settings['url']}sitemap.xml\n", encoding="utf-8", newline="\n")


class Preview(http.server.SimpleHTTPRequestHandler):
    """Shows the built site, and keeps the browser from holding on to pages and pictures of an earlier build."""

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="append", default=[], metavar="REPO=FOLDER",
                        help="read a project's documentation from a folder instead of GitHub")
    parser.add_argument("--serve", action="store_true", help="then show the site at http://localhost:8000")
    args = parser.parse_args()
    settings = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
    local = dict(item.split("=", 1) for item in args.local)

    def sources(repo, branch):
        return LocalFiles(local[repo]) if repo in local else GitHubFiles(settings["owner"], repo, branch)

    try:
        # The last site stays in place until the new one is complete.
        new = OUT.with_name("site-new")
        build(settings, sources, new, functools.partial(latest_release, settings["owner"]))
        shutil.rmtree(OUT, ignore_errors=True)
        new.rename(OUT)
    except (BuildError, OSError) as error:
        sys.exit(f"Could not build the site: {error}")
    print(f"Built {len(list(OUT.rglob('*.html')))} pages in {OUT}")
    if args.serve:
        handler = functools.partial(Preview, directory=OUT)
        print("Open http://localhost:8000 (Ctrl+C stops it)", flush=True)
        try:
            http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
