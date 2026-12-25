"""Turning a project's Markdown into pages."""

import io
import json
import sys
import tempfile
import tomllib
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from PIL import Image

import build
import check_site


def png(width, height):
    data = io.BytesIO()
    Image.new("RGB", (width, height), "teal").save(data, "PNG")
    return data.getvalue()


PNG = png(20, 10)
RELEASE = {"tag_name": "v1.2.3", "published_at": "2026-12-04T21:55:27Z", "assets": [
    {"name": f"Thing-{version}.zip", "size": 151438, "browser_download_url": f"https://github.com/someone/Thing/releases/download/v1.2.3/Thing-{version}.zip"} for version in ("9.1", "10.0")
] + [{"name": "sha256sums.txt", "size": 1, "browser_download_url": "x"}]}

GUIDE = """# 📘 Installation Guide

## ⚙️ Requirements

- [ ] **Windows 11**
- ✅ A "quoted" thing

## 🚀 Installation

### Step 1: Download it

Get it, then see [Troubleshooting](#-troubleshooting) or [what works](site/index.md#-what-works).

### Step 2: Run it

```powershell
.\\run.ps1 -CheckOnly
# ## not a heading
```

---

## 🛠️ Building from Source

Not on the site.

## 🐛 Troubleshooting

### Issue 1: It says "no"

Read the [README](../README.md#more).
"""

INDEX = """---
title: Front
description: About it
---

Hello <script>alert(1)</script>

<!-- keyboard -->

**[Install](../INSTALLATION_GUIDE.md)** [Other](../INSTALLATION_GUIDE.md#-installation)

## ✨ What works

![A picture](../images/a.png "A caption")

<!-- columns -->

### One

First

### Two

Second

<!-- /columns -->

## After
"""


class Files(dict):
    def has(self, path):
        return path in self

    def read(self, path):
        if path not in self:
            raise build.BuildError(f"{path} is missing")
        return self[path] if isinstance(self[path], bytes) else self[path].encode()


def settings():
    guide = {"source": "docs/INSTALLATION_GUIDE.md", "description": "d"}
    return {
        "title": "Tools", "intro": "Mine.", "url": "https://example.test/", "owner": "someone",
        "groups": [{"name": "G", "projects": [{"repo": "Thing", "colour": "#FF0000", "text": "T", "section": "thing"}, {"repo": "Other", "colour": "#00FF00", "text": "O"}]}],
        "sections": {"thing": {"repo": "Thing", "branch": "master", "licence": "a licence", "pages": [
            {"slug": "index", "menu": "Overview", "source": "docs/site/index.md"},
            {"slug": "install", "menu": "Install", "title": "Install", "sections": ["Requirements", "Installation"], "rename": {"Download it": "Get <it>"}, **guide},
            {"slug": "help", "menu": "Help", "title": "Help", "sections": ["Troubleshooting"], **guide},
        ]}},
    }


def made(guide=GUIDE, index=INDEX, chosen=None, more=None, release=None, look=lambda out: None):
    files = Files({**(more or {}), "docs/INSTALLATION_GUIDE.md": guide, "docs/site/index.md": index, "docs/images/a.png": PNG, "docs/images/b.png": PNG})
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "site"
        build.build(chosen or settings(), lambda repo, branch: files, out, lambda repo: release)
        look(out)
        problems, _ = check_site.check(out)
        return {str(f.relative_to(out).as_posix()): f.read_text(encoding="utf-8") for f in out.rglob("*.html")}, [p for p in problems if "preview" not in p]


class BuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages, cls.problems = made()
        index = INDEX.replace("<!-- keyboard -->\n", "")
        row = '\n<p>\n<img src="../images/a.png" alt="One" onerror="alert(1)" width="260">\n<img src="../images/b.png" alt="Two">\n</p>\n'
        cls.dark, _ = made(index=index + row, more={"docs/images/dark/a.png": PNG})

    def test_writes_every_page_with_working_links(self):
        self.assertEqual(sorted(self.pages), ["404.html", "index.html", "thing/help.html", "thing/index.html", "thing/install.html"])
        self.assertEqual(self.problems, [])

    def test_steps_become_a_numbered_list(self):
        page = self.pages["thing/install.html"]
        self.assertIn('<ol class="steps"><li><h3 id="download-it">Get &lt;it&gt;</h3>', page)
        self.assertEqual(page.count('<ol class="steps">'), 1)
        self.assertEqual(page.count("<li><h3"), 2)

    def test_commands_keep_every_word_and_get_a_copy_button(self):
        self.assertIn(".\\run.ps1 -CheckOnly\n# ## not a heading</pre><button", self.pages["thing/install.html"])

    def test_only_the_chosen_sections_are_used(self):
        self.assertNotIn("Not on the site", self.pages["thing/install.html"])
        self.assertNotIn("It says", self.pages["thing/install.html"])

    def test_issues_become_answers_that_open(self):
        self.assertIn('<details id="it-says-no"><summary>It says “no”</summary><div>', self.pages["thing/help.html"])

    def test_emoji_and_tick_boxes_are_left_out(self):
        page = self.pages["thing/install.html"]
        self.assertIn('<h2 id="requirements">Requirements</h2>', page)
        for left_over in ("⚙", "🚀", "✅", "[ ]"):
            self.assertNotIn(left_over, page)
        self.assertIn("A “quoted” thing", page)

    def test_links_point_at_the_site_or_github(self):
        page = self.pages["thing/install.html"]
        self.assertIn('href="help.html"', page)
        self.assertIn('href="index.html#what-works"', page)
        self.assertIn('href="https://github.com/someone/Thing/blob/master/README.md#more"', self.pages["thing/help.html"])

    def test_overview_parts(self):
        page = self.pages["thing/index.html"]
        self.assertIn('data-keyboard="paint"', page)
        self.assertIn('<a class="btn" href="install.html">Install</a>', page)
        self.assertIn('<section class="two"><div><h3 id="one">One</h3>', page)
        self.assertIn('width="20" height="10"', page)
        self.assertIn("<figcaption>A caption</figcaption>", page)
        self.assertNotIn("@@", page)

    def test_html_in_the_text_is_shown_not_run(self):
        self.assertIn("&lt;script&gt;alert(1)", self.pages["thing/index.html"])

    def test_parts_from_several_files_share_a_page(self):
        readme = "# Thing\n\n## Use\n\n### Which one?\n\nThis one.\n\n#### Older\n\nText\n\n## Fix\n\n### \"No\" again\n\nAnswer\n"
        chosen = settings()
        page = {"slug": "help", "menu": "Help", "title": "Help", "description": "d", "fold": True, "parts": [
            {"source": "docs/INSTALLATION_GUIDE.md", "sections": ["Troubleshooting"]},
            {"source": "README.md", "sections": ["Fix"]},
        ]}
        chosen["sections"]["thing"]["pages"][2] = page
        chosen["sections"]["thing"]["pages"][1] = {"slug": "install", "menu": "I", "title": "I", "description": "d", "parts": [
            {"source": "README.md", "sections": ["Which one?"], "alone": False},
            {"source": "docs/INSTALLATION_GUIDE.md", "sections": ["Requirements", "Installation"]},
        ]}
        guide = GUIDE.replace("README.md#more", "README.md#which-one")
        pages, problems = made(guide, chosen=chosen, more={"README.md": readme})
        self.assertEqual(problems, [])
        self.assertIn('<h2 id="which-one">Which one?</h2>', pages["thing/install.html"])
        self.assertIn('<h3 id="older">', pages["thing/install.html"])
        self.assertIn('href="install.html#which-one"', pages["thing/help.html"])
        self.assertIn("<summary>“No” again</summary>", pages["thing/help.html"])
        self.assertEqual(pages["thing/help.html"].count("<details"), 2)

    def test_first_picture_is_the_hero_and_follows_the_theme(self):
        page = self.dark["thing/index.html"]
        self.assertNotIn('data-keyboard="paint"', page)
        self.assertEqual(page.count('<figure class="hero">'), 1)
        self.assertIn('<img class="on-light" src="images/a.webp"', page)
        self.assertIn('<img class="on-dark" src="images/a.dark.webp"', page)
        self.assertIn("--bar:#FF0000", page)

    def test_a_picture_without_another_version_stays_as_it_is(self):
        self.assertIn('<img src="images/b.webp"', self.dark["thing/index.html"])
        pages, _ = made(more={"docs/images/light/a.png": PNG})
        self.assertIn('<img class="on-light" src="images/a.light.webp"', pages["thing/index.html"])
        self.assertIn('<img class="on-dark" src="thing/images/a.webp"', pages["index.html"])

    def test_pictures_can_be_left_out(self):
        chosen, index = settings(), INDEX + "\n![Two](../images/b.png)\n"
        self.assertIn("images/b.webp", made(index=index)[0]["thing/index.html"])
        page = chosen["sections"]["thing"]["pages"][0]
        page["skip_pictures"] = ["b"]
        pages, _ = made(index=index, chosen=chosen)
        self.assertNotIn("images/b.webp", pages["thing/index.html"])
        self.assertIn("images/a.webp", pages["thing/index.html"])
        page["skip_pictures"] = ["none"]
        with self.assertRaisesRegex(build.BuildError, "no picture called none"):
            made(index=index, chosen=chosen)

    def test_a_row_of_pictures_is_rebuilt_not_copied(self):
        page = self.dark["thing/index.html"]
        self.assertIn('<div class="phones"><figure>', page)
        self.assertEqual(page.count("<figure>"), 2)
        self.assertNotIn("onerror", page)

    def test_shows_the_latest_release(self):
        chosen = settings()
        chosen["sections"]["thing"] |= {"download_name": r"-([\d.]+)\.zip$", "download_label": "For {}"}
        pages, problems = made(chosen=chosen, release=RELEASE)
        self.assertEqual(problems, [])
        for name in ("thing/index.html", "thing/install.html"):
            self.assertIn("Version 1.2.3, released 4 December 2026.", pages[name])
            self.assertLess(pages[name].index("For 10.0"), pages[name].index("For 9.1"))
            self.assertNotIn("sha256sums", pages[name])
        self.assertIn('"softwareVersion": "1.2.3"', pages["thing/index.html"])
        self.assertIn("Version 1.2.3, 4 December 2026.", pages["index.html"])
        self.assertIn("Not released yet.", self.pages["index.html"])

    def test_a_download_from_elsewhere_stops_the_build(self):
        bad = {**RELEASE, "assets": [{"name": "Thing.zip", "size": 1, "browser_download_url": "https://example.test/Thing.zip"}]}
        for release, message in ((bad, "own downloads"), ({**RELEASE, "assets": []}, "no file to download")):
            with self.subTest(message), self.assertRaisesRegex(build.BuildError, message):
                made(release=release)

    def test_search_covers_every_part_of_a_page(self):
        found = []
        made(look=lambda out: found.extend(json.loads((out / "search.json").read_text(encoding="utf-8"))))
        entries = {entry[0]: entry for entry in found}
        self.assertEqual(entries["thing/help.html#it-says-no"][3], "It says “no”")
        self.assertIn("run.ps1 -CheckOnly", entries["thing/install.html#run-it"][4])
        self.assertNotIn("Copy", entries["thing/install.html#run-it"][4])
        self.assertIn("https://github.com/someone/Other", entries)

    def test_wide_pictures_get_a_smaller_copy(self):
        sizes = {}

        def look(out):
            for file in out.glob("thing/images/*"):
                with Image.open(file) as picture:
                    sizes[file.name] = (picture.format, picture.size)

        pages, _ = made(more={"docs/images/wide.png": png(1600, 1000)}, index=INDEX.replace("a.png", "wide.png"), look=look)
        self.assertEqual(sizes, {"wide.webp": ("WEBP", (1600, 1000)), "wide-800.webp": ("WEBP", (800, 500))})
        self.assertIn('srcset="images/wide-800.webp 800w, images/wide.webp 1600w"', pages["thing/index.html"])

    def test_reaching_githubs_limit_is_explained(self):
        full = urllib.error.HTTPError("https://api.github.com", 403, "rate limit exceeded", {}, None)
        with mock.patch("urllib.request.urlopen", side_effect=full), self.assertRaisesRegex(build.BuildError, "hourly limit"):
            build.latest_release("someone", "Thing")

    def test_donations_show_only_when_there_are_links(self):
        self.assertNotIn("Support my work", "".join(self.pages.values()))
        chosen = settings() | {"donate": {"paypal": "https://paypal.me/someone", "revolut": ""}}
        pages, problems = made(chosen=chosen)
        self.assertEqual(problems, [])
        self.assertIn('href="https://paypal.me/someone" rel="noopener">Donate with PayPal', pages["index.html"])
        self.assertNotIn("Revolut", pages["index.html"])
        self.assertIn('href="../index.html#support"', pages["thing/help.html"])

    def test_a_wrong_donation_link_stops_the_build(self):
        for donate in ({"paypal": "https://paypa1.me/someone"}, {"revolut": "http://revolut.me/someone"}, {"revolut": "https://revolut.me/some/one"}, {"other": "https://example.test"}):
            with self.subTest(donate), self.assertRaisesRegex(build.BuildError, "link"):
                made(chosen=settings() | {"donate": donate})

    def test_sitemap_lists_the_pages(self):
        text = []
        made(look=lambda out: text.append((out / "sitemap.xml").read_text(encoding="utf-8")))
        self.assertIn("<loc>https://example.test/thing/</loc>", text[0])
        self.assertNotIn("404", text[0])

    def test_mistakes_stop_the_build(self):
        for guide, index, message in (
            (GUIDE.replace("## 🚀 Installation", "## Setup"), INDEX, "no section called Installation"),
            (GUIDE.replace("#-what-works", "#gone"), INDEX, "heading that does not exist"),
            (GUIDE.replace("### Step 1: Download it", "### Step 1: Fetch it"), INDEX, "to rename"),
            (GUIDE, INDEX.replace("a.png", "c.png"), "c.png is missing"),
            (GUIDE, INDEX.replace("title: Front\n", ""), "needs a title"),
            (GUIDE, INDEX.replace("<!-- /columns -->", ""), "columns marker"),
            (GUIDE.replace("../README.md", "../../x.md"), INDEX, "outside its repository"),
        ):
            with self.subTest(message), self.assertRaisesRegex(build.BuildError, message):
                made(guide, index)

    def test_local_files_stay_in_their_folder(self):
        with tempfile.TemporaryDirectory() as folder, self.assertRaises(build.BuildError):
            build.LocalFiles(folder).read("../outside.md")

    def test_settings_file_is_complete(self):
        real = tomllib.loads((build.ROOT / "site.toml").read_text(encoding="utf-8"))
        for group in real["groups"]:
            for project in group["projects"]:
                self.assertRegex(project["colour"], r"^#[0-9A-F]{6}$")
                self.assertIn(project.get("section", "legion"), real["sections"])
        for section in real["sections"].values():
            self.assertTrue(section["licence"])


class CheckTests(unittest.TestCase):
    def test_reports_what_is_broken(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "index.html").write_text('<a href="gone.html"></a><a href="#no"></a><img src="x.png"><b id="a"></b><b id="a"></b>')
            problems, _ = check_site.check(folder)
        self.assertEqual(len(problems), 5)


if __name__ == "__main__":
    unittest.main()
