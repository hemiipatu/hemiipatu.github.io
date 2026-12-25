# 📘 Installation Guide - hemiipatu.github.io

How to build the site on your PC, check it and publish it. To only read it, open [hemiipatu.github.io](https://hemiipatu.github.io/).

## 📋 Table of Contents

1. [Requirements](#️-requirements)
2. [Installation](#-installation)
3. [Publishing](#-publishing)
4. [Verification Steps](#-verification-steps)
5. [Updating](#-updating)
6. [Troubleshooting](#-troubleshooting)
7. [Uninstallation](#️-uninstallation)
8. [Security Notes](#-security-notes)
9. [Support and Related Resources](#-support-and-related-resources)

---

## ⚙️ Requirements

### Prerequisites Checklist

- [ ] **[Python 3.11 or later](https://www.python.org/downloads/)**, on Windows, Linux or macOS
- [ ] **Internet connection**, to read the projects' documentation from GitHub
- [ ] **A writable folder** for hemiipatu.github.io

### What Gets Installed

This installation will:
- ✅ Put three Python packages, Jinja2, markdown-it-py and Pillow, in a virtual environment in the project's folder
- ✅ Write the site to `dist/site`
- ✅ **NOT** change anything outside the project's folder

---

## 🚀 Installation

### Step 1: Download hemiipatu.github.io

```bash
git clone https://github.com/hemiipatu/hemiipatu.github.io.git
cd hemiipatu.github.io
```

### Step 2: Install the packages

On Windows, in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

On Linux or macOS, use `python3`, and `.venv/bin/python` in place of `.\.venv\Scripts\python` from here on.

### Step 3: Build and open the site

```powershell
.\.venv\Scripts\python build.py --serve
```

Open `http://localhost:8000`. Ctrl+C stops it. Pages also open straight from `dist/site`, without the animation between pages.

---

## 📤 Publishing

Merging to `master` publishes the site, through the **Publish the Site** workflow. It also runs every day, and by hand from the Actions tab.

In a new repository, set **Settings > Pages > Source** to **GitHub Actions** first.

---

## ✅ Verification Steps

### Check 1: The links and pictures work

```powershell
.\.venv\Scripts\python check_site.py
```

It ends with **0 problems**.

### Check 2: The pages work in a browser

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
.\.venv\Scripts\python -m playwright install chromium
.\.venv\Scripts\python tests\browser.py
```

This downloads a copy of Chromium to your user folder, so it is optional: CI runs the same check.

---

## 🔄 Updating

1. Get the latest version with `git pull`
2. Install the packages again, as in Step 2
3. Build the site again

---

## 🐛 Troubleshooting

### Issue 1: "Could not build the site"

**Cause:** a file, heading or picture the site needs is missing from a project's documentation. The message names it.

**Solution:** correct that file, or `site.toml` if the heading was renamed on purpose. Until then the site stays as it was, both here and online.

If the message is about GitHub's hourly limit instead, wait an hour, or put a GitHub access token in the `GITHUB_TOKEN` environment variable. The token needs no permissions.

---

### Issue 2: "No module named markdown_it"

**Cause:** the packages are not installed for the Python that is running.

**Solution:** follow Step 2, and run `build.py` with the Python in `.venv`.

More problems and answers: [README Troubleshooting](../README.md#-troubleshooting).

---

## 🗑️ Uninstallation

Delete the hemiipatu.github.io folder. Nothing is stored outside it, apart from Chromium if you installed it for the browser checks (`python -m playwright uninstall` removes it, before you delete the folder).

---

## 🔒 Security Notes

- **No tracking:** the site has no cookies, visitor tracking or outside scripts.
- **No credentials:** the build reads public files and works without an access token. On GitHub it uses the workflow's own read-only one, only for a higher limit on requests.
- **Network use:** the build downloads each project's public files from GitHub. `--serve` answers only this PC.

To report a vulnerability privately, see the [Security Policy](../SECURITY.md).

---

## 📚 Support and Related Resources

If you encounter issues not covered here:

1. **Check the main [README.md](../README.md)** for usage and troubleshooting
2. **Search GitHub issues:** https://github.com/hemiipatu/hemiipatu.github.io/issues
3. **Create a new issue** with:
   - Operating system and Python version
   - Full error message
   - Steps to reproduce the issue

- [GitHub Pages](https://docs.github.com/en/pages)

---

**Last Updated:** December 2026
