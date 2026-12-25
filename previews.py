#!/usr/bin/env python3
"""Redraw the pictures shown when a page is shared (assets/preview*.png). Run build.py before and after.

BROWSER can name a Chromium to use.
"""

import functools
import http.server
import os
import threading

from playwright.sync_api import sync_playwright

from build import OUT, ROOT

HIDE = ".top>:not(.home),.pointer,.projects,.sub,.release,.controls,.about{display:none!important}"
HOME = HIDE + ".full{min-height:630px!important}.front{display:block!important}.front .deck{width:46rem;margin:1.2rem auto 0!important}.wrap{width:62rem!important}.intro h1{padding-top:.4rem;font-size:3.1rem}"
PROJECT = HIDE + ".wrap{width:64rem!important}.field h1{padding-top:.6rem;font-size:3.4rem}.lead .hero,.lead .deck{margin-top:1.6rem}"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=OUT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_playwright() as play:
        browser = play.chromium.launch(executable_path=os.environ.get("BROWSER"))
        page = browser.new_page(viewport={"width": 1200, "height": 630}, reduced_motion="reduce")
        for folder in ["", *sorted(f.parent.name for f in OUT.glob("*/index.html"))]:
            page.goto(f"http://127.0.0.1:{server.server_port}/{folder}")
            page.add_style_tag(content=PROJECT if folder else HOME)
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            name = f"preview-{folder}.png" if folder else "preview.png"
            page.screenshot(path=ROOT / "assets" / name)
            print(f"Drew assets/{name}")
        browser.close()


if __name__ == "__main__":
    main()
