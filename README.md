<p align="center">
  <picture>
    <source srcset="assets/brand/logo-dark.svg" media="(prefers-color-scheme: dark)">
    <img src="assets/brand/logo-light.svg" alt="hemiipatu" width="320">
  </picture>
</p>

# hemiipatu.github.io

> The website for my projects, built from the documentation in their own repositories.

![GitHub issues](https://img.shields.io/github/issues/hemiipatu/hemiipatu.github.io?style=for-the-badge)
![GitHub closed issues](https://img.shields.io/github/issues-closed/hemiipatu/hemiipatu.github.io?style=for-the-badge)
[![License: GPL v3](https://img.shields.io/badge/license-gplv3-blue.svg?style=for-the-badge)](https://www.gnu.org/licenses/gpl-3.0)
[![Maintenance](https://img.shields.io/badge/maintained%3f-yes-green.svg?style=for-the-badge)](https://github.com/hemiipatu/hemiipatu.github.io/graphs/commit-activity)
![GitHub contributors](https://img.shields.io/github/contributors/hemiipatu/hemiipatu.github.io?style=for-the-badge)
![GitHub commit activity](https://img.shields.io/github/commit-activity/m/hemiipatu/hemiipatu.github.io?style=for-the-badge)
[![CI](https://img.shields.io/github/actions/workflow/status/hemiipatu/hemiipatu.github.io/ci.yml?branch=master&label=ci&style=for-the-badge)](https://github.com/hemiipatu/hemiipatu.github.io/actions/workflows/ci.yml)

## 📋 Overview

**hemiipatu.github.io** is the website for my projects, at [hemiipatu.github.io](https://hemiipatu.github.io/). It has a front page listing them, and a section for each project that needs more than a README.

### What It Does

1. **Builds pages from each project's own documentation:** the text stays in that project's repository, so a change to the code and its guide go in the same pull request.
2. **Checks before publishing:** a broken link, a missing picture or a missing heading stops the build, and the site stays as it was.
3. **Rebuilds every day:** changes to a project's documentation, and its new releases, appear without touching this repository.

## ⚙️ Requirements

- **Python 3.11 or later**, on Windows, Linux or macOS, to build the site
- **Internet access**, to read the projects' documentation from GitHub

Visitors need only a browser.

## 🚀 Quick Start

For the full steps, see the [Installation Guide](docs/INSTALLATION_GUIDE.md).

1. **Clone or download** this repository:
   ```bash
   git clone https://github.com/hemiipatu/hemiipatu.github.io.git
   cd hemiipatu.github.io
   ```

2. **Install the packages it uses:**
   ```bash
   python -m pip install -r requirements.txt
   ```

3. **Build and open the site** at `http://localhost:8000`:
   ```bash
   python build.py --serve
   ```

### Usage

| Task | Command |
|------|---------|
| Build the site into `dist/site` | `python build.py` |
| Build it and show it on this PC | `python build.py --serve` |
| Try documentation that is not on GitHub yet | `python build.py --serve --local LegionDynamicLighting=../LegionDynamicLighting` |
| Check links and pictures | `python check_site.py` |
| Redraw the pictures shown when a page is shared | `python previews.py`, after a build |

## 🏗️ Architecture Diagram

```
site.toml             README, docs/ and latest release of each project
    ↓                                    ↓
    └──────────→  build.py  ←────────────┘
                     ↓  templates/ and assets/
                 dist/site
                     ↓  check_site.py
                GitHub Pages
```

## 📁 Directory Structure

```
hemiipatu.github.io/
├── .github/
│   ├── ISSUE_TEMPLATE/                 (Issue forms and chooser settings)
│   ├── workflows/                      (CI, CodeQL and publishing)
│   └── pull_request_template.md        (Pull request checklist)
├── assets/                             (Styles, script, fonts and pictures, copied as they are)
│   └── brand/                          (The logo)
├── docs/
│   └── INSTALLATION_GUIDE.md           (Building and publishing)
├── templates/                          (The pages' HTML)
├── tests/                              (Unit tests, and checks in a browser)
├── CONTRIBUTING.md                     (Commit message conventions)
├── LICENSE
├── README.md
├── SECURITY.md                         (Vulnerability reporting)
├── build.py                            (Builds the site)
├── check_site.py                       (Checks the built site)
├── previews.py                         (Redraws the pictures shown when a page is shared)
├── requirements.txt                    (Packages the build uses)
├── requirements-dev.txt                (Packages the checks use)
├── ruff.toml                           (Lint settings)
└── site.toml                           (What the site shows)
```

## 🧩 Components

### 1. **build.py** - Builds the site
- **Platform:** All
- **Features:**
  - Reads each project's README and `docs/` folder from GitHub, or from a folder with `--local`
  - Turns "Step 1:" headings into numbered steps, and "Issue 1:" headings into answers that open
  - Points links at the page on the site, or at GitHub when there is none
  - Shows each project's latest release, with a button for each download
  - Saves pictures as WebP, with a smaller copy of wide ones for phones
  - Writes the search index, and a sitemap for search engines
  - Stops with a message when something the site needs is missing

### 2. **assets/site.js** - The keyboard drawing, search and pictures
- **Platform:** Browsers
- **Features:**
  - Spells the project being pointed at on the front page
  - Shows and paints layouts on the LegionDynamicLighting page, with a mouse, touch or the keyboard
  - Searches every page with **Ctrl+K** or **/**, lighting the keys as you type. The index loads only when search opens
  - Opens pictures over the page, with arrow keys or swiping between them
  - The site still reads normally with scripts turned off

### 3. **assets/site.css** - Look and motion
- **Platform:** Browsers
- **Features:**
  - Dark to begin with. The foot of each page has a choice of **Dark**, **Light** or **Match system**
  - A slow background of keys and light, with a **Pause the background** button at the foot of each page
  - Short animations. These and the background are turned off for visitors who have animations off in their system settings

## ⚙️ Configuration

Everything is in `site.toml`:

- **Add a project to the front page:** add a `[[groups.projects]]` block with its `repo`, `colour` (the keyboard's colour when it is pointed at) and `text`.
- **Give a project its own section:** add `section = "name"` to that block, and a `[sections.name]` block with its pages. Each page names a Markdown file in the project's `docs/` folder.
- **Use part of a file:** `sections` picks headings from it, `skip` leaves headings out, `skip_pictures` leaves pictures out, and `rename` gives headings another name on the site. The `[rename]` block at the top does that for every page.
- **Put several files on one page:** `parts` lists them, each with its own `sections`.
- **Turn headings into answers that open:** `fold = true`, for troubleshooting pages.
- **Choose what a release offers:** `download_name` is a pattern for the files to offer, and `download_label` is the button's text. Without them, every zip is offered. A project with no release yet says so.
- **Accept donations:** fill in `paypal` or `revolut` in the `[donate]` block. The front page then gets a **Support my work** part, and every page a link to it. The build stops if a link leads anywhere but PayPal or Revolut.

After adding a section, run `python previews.py` to make its picture for shared links.

A page's file starts with its title and description, unless `site.toml` gives them:

```markdown
---
title: Supported keyboards
description: Which keyboards work, and how to check yours.
---
```

Pictures follow the page's colours: when a picture in `docs/images/` has one of the same name in `docs/images/dark/` (or `docs/images/light/`, if the original is dark), the site shows whichever matches.

Two comments, which GitHub does not show, place things on the page: `<!-- keyboard -->` for the keyboard drawing, and `<!-- columns -->` to `<!-- /columns -->` to put third-level headings side by side.

### Logo

The logo is a circle cut in half and slid apart, because "hemi" means half, beside the name in the Jost typeface. Its teal is the light of the keyboard on the front page. The files are in `assets/brand/`:

| File | Use it for |
|------|------------|
| `logo-dark.svg`, `logo-light.svg` | The halves and the name, on dark and on light backgrounds. The site's header uses the dark one |
| `mark-dark.svg`, `mark-light.svg` | The halves on their own, on dark and on light backgrounds |
| `avatar-dark.png`, `avatar-light.png` | Profile pictures, on blue-black or pale grey; they fit a round crop |
| `mark.svg` | Browser tabs: it follows the light or dark setting |

| Colour | On dark | On light |
|--------|---------|----------|
| Halves | `#34D8CA` | `#00766D` |
| Name | `#E3ECF1` | `#0B1A24` |
| Background | `#0A1724` | `#E4E9EC` |

## 🐛 Troubleshooting

### A change to a project's documentation is not on the site

**Problem:** the text on GitHub is newer than the site.

**Solutions:**
1. **Wait for the daily build**, or run **Publish the Site** from the Actions tab.
2. **Look at the last run:** if it failed, its log names the file and what is missing.
3. **Check the daily build is still on:** GitHub turns off scheduled workflows in public repositories after 60 days without activity. The Actions tab offers to turn it on again.

## 🔒 Security

- The site has no cookies, visitor tracking, forms or outside scripts, and its fonts are hosted with it.
- It stores two things, which stay in your browser: whether you paused the background, and your choice of colours.
- What you type in search never leaves your browser.
- Downloads always come from the project's own GitHub releases: the build stops if a release points anywhere else.
- HTML in a project's documentation is shown as text, never run. The one exception is a row of screenshots, which is rebuilt from its picture names.
- The build reads public files only, and unpacks nothing to disk. It works without an access token: on GitHub it uses the workflow's own read-only one, only for a higher limit on requests.
- Only the publishing job may write to GitHub Pages.

To report a vulnerability privately, see the [Security Policy](SECURITY.md).

### Automated Checks

- CI runs the tests, builds the site, checks its links and pictures, and opens every page in a browser at phone and desktop sizes, on pushes and pull requests.
- CodeQL scans the code and GitHub Actions workflows on pushes, pull requests, and weekly.
- Dependabot checks weekly for updates to the GitHub Actions and Python packages.

## 🛠️ Building

### Requirements

- **To build:** Python 3.11 or later and `requirements.txt`
- **To run the checks:** `requirements-dev.txt`, and Chromium for the browser checks (`python -m playwright install chromium`)

### Build

```bash
python build.py
python check_site.py
```

The site is written to `dist/site`.

## 📚 File Reference

| File | Purpose | Platform |
|------|---------|----------|
| `.github/ISSUE_TEMPLATE/config.yml` | Issue chooser settings and support links | All |
| `.github/ISSUE_TEMPLATE/issue.yml` | Form for reporting issues and suggestions | All |
| `.github/pull_request_template.md` | Pull request checklist | All |
| `.github/workflows/ci.yml` | Build and test checks | All |
| `.github/workflows/codeql.yml` | CodeQL security analysis | All |
| `.github/dependabot.yml` | Weekly GitHub Actions updates | All |
| `.github/workflows/pages.yml` | Builds, checks and publishes the site | All |
| `assets/` | Styles, script, font and pictures | Browsers |
| `assets/brand/` | The logo | All |
| `build.py` | Builds the site into `dist/site` | All |
| `check_site.py` | Checks the built site's links and pictures | All |
| `previews.py` | Redraws the pictures shown when a page is shared | All |
| `site.toml` | The projects and pages the site shows | All |
| `templates/` | The pages' HTML | All |
| `tests/test_build.py` | Unit tests | All |
| `tests/browser.py` | Checks in a real browser | All |
| `requirements.txt`, `requirements-dev.txt` | Packages for building and for checking | All |
| `ruff.toml` | Lint settings | All |
| `docs/INSTALLATION_GUIDE.md` | Building and publishing | All |
| `CONTRIBUTING.md` | Commit message and release conventions | All |
| `SECURITY.md` | How to report a vulnerability privately | All |
| `.editorconfig` | Line endings, indentation and encoding for editors | All |
| `LICENSE` | GPL v3 License | All |
| `README.md` | This file | All |

## 📄 License

This project is licensed under the **GNU General Public License v3.0**. See [LICENSE](LICENSE) file for details.

The fonts are under the SIL Open Font License: [Jost](assets/jost-LICENSE.txt) and [Sofia Sans](assets/sofia-sans-LICENSE.txt).

## 🤝 Contributing

To report issues or suggest improvements:

1. **Check existing issues:** [https://github.com/hemiipatu/hemiipatu.github.io/issues](https://github.com/hemiipatu/hemiipatu.github.io/issues)
2. **Submit a new issue:** [https://github.com/hemiipatu/hemiipatu.github.io/issues/new/choose](https://github.com/hemiipatu/hemiipatu.github.io/issues/new/choose)
3. **Provide details:**
   - The page's address, and your browser and device
   - Full error message or description of unexpected behaviour
   - Steps to reproduce the issue

See [CONTRIBUTING.md](CONTRIBUTING.md) for commit message conventions.

## 🔗 Related Resources

- [GitHub Pages](https://docs.github.com/en/pages)
- [Jost](https://github.com/indestructible-type/Jost)
- [Sofia Sans](https://github.com/lettersoup/Sofia-Sans)

---

**Last Updated:** December 2026
