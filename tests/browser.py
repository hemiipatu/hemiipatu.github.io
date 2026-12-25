#!/usr/bin/env python3
"""Open the built site in Chromium. Run build.py first. BROWSER can name a Chromium to use."""

import functools
import http.server
import os
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent / "dist" / "site"
PHONE, DESKTOP = {"width": 360, "height": 740}, {"width": 1360, "height": 900}
LIT = "colour => [...document.querySelectorAll('.key')].filter(k => k.style.getPropertyValue('--c') === colour).map(k => k.innerText).join('')"
ANIMATED = "() => document.getAnimations().length"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Server(http.server.ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass  # the browser moved on before the answer was sent


def main():
    server = Server(("127.0.0.1", 0), functools.partial(Quiet, directory=OUT))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}/"
    pages = [f.relative_to(OUT).as_posix() for f in sorted(OUT.rglob("*.html"))]
    shots = os.environ.get("SHOTS")
    problems, checks = [], 0

    def expect(what, got, wanted=True):
        nonlocal checks
        checks += 1
        if got != wanted:
            problems.append(f"{what}: got {got!r}, wanted {wanted!r}")

    with sync_playwright() as play:
        browser = play.chromium.launch(executable_path=os.environ.get("BROWSER"))

        def open_context(**options):
            context = browser.new_context(**options)
            context.on("weberror", lambda error: problems.append(f"script error: {error.error}"))
            # Moving to another page cuts off what was still loading, which is not a fault.
            context.on("requestfailed", lambda request: "ERR_ABORTED" in request.failure or problems.append(f"did not load: {request.url} ({request.failure})"))
            return context

        for size, view in (("phone", PHONE), ("desktop", DESKTOP)):
            for scheme in ("light", "dark"):
                context = open_context(viewport=view, reduced_motion="reduce")
                context.add_init_script(f"try {{ localStorage.setItem('theme', '{scheme}') }} catch {{}}")
                page = context.new_page()
                for name in pages:
                    page.goto(base + name)
                    # Pictures further down load when reached; wait for them and the font, so none is cut off.
                    page.evaluate("Promise.all([document.fonts.ready, ...[...document.images].filter(i => i.getClientRects().length).map(i => { i.loading = 'eager'; return i.decode(); })])")
                    page.wait_for_load_state("networkidle")
                    wide = page.evaluate("document.documentElement.scrollWidth - innerWidth")
                    expect(f"{name} on a {size} is too wide by", max(wide, 0), 0)
                    if shots:
                        page.screenshot(path=f"{shots}/{name.replace('/', '-')}-{size}-{scheme}.png", full_page=True)
                context.close()

        context = open_context(viewport=DESKTOP, permissions=["clipboard-read", "clipboard-write"])
        page = context.new_page()
        page.goto(base)
        for width, height in ((1702, 902), (1360, 900), (1920, 1080), (2560, 1440), (820, 1180), (360, 740)):
            page.set_viewport_size({"width": width, "height": height})
            expect(f"the top fills a {width} by {height} window", page.evaluate("document.querySelector('.field').getBoundingClientRect().bottom >= innerHeight"))
        page.set_viewport_size(DESKTOP)
        page.hover("[data-word=ASF-SAM]")
        expect("ASF-SAM on the keyboard", page.evaluate(LIT, "#00AAFF"), "ASFM")
        expect("the keys fade", page.evaluate(ANIMATED) > 0)
        expect("the keys near the mouse light up", page.evaluate("document.querySelector('.torch').classList.contains('on')"))
        page.goto(base)
        page.mouse.move(5, 5)
        page.wait_for_timeout(2900)
        expect("the keyboard types the name", page.evaluate(LIT, "#00DCC8"), "ETUIPAHM")
        slid = "() => new DOMMatrix(getComputedStyle(document.querySelector('.half'), '::before').transform).f"
        before = page.evaluate(slid)
        page.evaluate("document.querySelector('.half').scrollIntoView({block: 'center', behavior: 'instant'})")
        page.wait_for_timeout(200)
        expect("the half circle slides out", (before > 50, round(page.evaluate(slid))), (True, 0))
        page.goto(base + "asf-sam/install.html")
        page.locator(".toc a").nth(2).click()
        page.wait_for_timeout(900)
        expect("the contents list follows", page.locator(".toc a[aria-current]").all_inner_texts(), ["Install"])

        page.goto(base + "asf-sam/index.html")
        expect("ASF-SAM's colour", page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bar')").strip(), "#00AAFF")
        shown = "() => [...document.querySelectorAll('.hero img')].filter(i => i.getClientRects().length).map(i => i.src.split('/').pop()).join()"
        expect("dark to begin with", (page.evaluate("document.documentElement.dataset.theme"), page.evaluate(shown)), ("dark", "games-list.dark.webp"))
        page.click("[data-theme-pick=light]")
        page.wait_for_function("document.documentElement.dataset.theme === 'light'")
        expect("the light screenshot", page.evaluate(shown), "games-list.webp")
        for name in ("legion/index", "legion/profiles", "asf-sam/gallery", "asf-freebies/gallery", "sam/gallery"):
            page.goto(f"{base}{name}.html")
            single = page.evaluate("[...document.querySelectorAll('main figure img:not(.on-light, .on-dark)')].map(i => i.src)")
            expect(f"{name}: every picture has a light and a dark version", single, [])
        page.goto(base + "asf-sam/install.html")
        expect("the theme is remembered", page.evaluate("document.documentElement.dataset.theme"), "light")
        page.click("[data-theme-pick=auto]")
        page.wait_for_timeout(400)
        page.emulate_media(color_scheme="dark")
        page.wait_for_function("document.documentElement.dataset.theme === 'dark'")
        page.emulate_media(color_scheme="light")
        page.wait_for_function("document.documentElement.dataset.theme === 'light'")
        page.click("[data-theme-pick=dark]")
        page.wait_for_timeout(400)
        expect("a download for each ASF version", page.locator(".release .btn").count() in (0, 2))

        page.keyboard.press("Control+k")
        page.wait_for_selector(".answers a")
        expect("search starts with the projects", page.locator(".answers a").count(), 7)
        page.keyboard.type("blank page")
        page.wait_for_timeout(200)
        expect("search lights the keys", page.evaluate(LIT, "#00DCC8"), "EPAGKLBN")
        page.fill(".ask input", "resume")
        page.wait_for_function("document.querySelector('.answers p').textContent.includes('result')")
        expect("search finds a heading first", page.locator(".answers b").first.inner_text().lower().count("resuming") + page.locator(".answers mark").count() > 0)
        page.fill(".ask input", "zzzz")
        expect("search says when nothing matches", page.inner_text(".answers p").startswith("Nothing matches"))
        page.fill(".ask input", "asf-freebies menu")
        page.keyboard.press("ArrowDown")
        expect("arrow keys reach the results", page.evaluate("document.activeElement.parentNode.parentNode.className"), "answers")
        page.keyboard.press("Enter")
        page.wait_for_url("**/asf-freebies/**")
        page.keyboard.press("/")
        page.wait_for_selector(".search[open]")
        page.keyboard.type("lock")
        page.keyboard.press("Escape")  # once, even with something typed
        page.wait_for_selector(".search[open]", state="hidden")

        page.goto(base + "asf-sam/gallery.html")
        total = page.locator("main figure>a").count()
        page.locator("main figure>a").nth(1).click()
        page.wait_for_selector(".viewer[open]")
        page.wait_for_timeout(700)
        expect("a picture opens", page.inner_text(".tools output"), f"2 of {total}")
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(900)
        expect("arrow keys change the picture", (page.inner_text(".tools output"), page.evaluate("Math.round(document.querySelector('.strip').scrollLeft / document.querySelector('.strip').clientWidth)")), (f"3 of {total}", 2))
        page.keyboard.press("Escape")
        page.wait_for_selector(".viewer[open]", state="hidden")
        expect("closing goes back to the picture", page.evaluate("[...document.querySelectorAll('main figure>a')].indexOf(document.activeElement)"), 2)

        page.goto(base + "legion/index.html")
        page.click("[data-layout=idle]")
        expect("the idle layout", len(page.evaluate(LIT, "#B700D6")) > 100)
        page.wait_for_timeout(700)
        first, last = (page.locator(".key").nth(n).bounding_box() for n in (39, 46))
        page.mouse.move(first["x"] + 9, first["y"] + 9)
        page.mouse.down()
        page.mouse.move(last["x"] + 9, last["y"] + 9, steps=25)
        page.mouse.up()
        expect("painting by dragging", page.evaluate(LIT, "#00DCC8"), "QWERTYUI")
        page.click(".sw[aria-label=Red]")
        page.locator(".key").nth(0).focus()
        for key in ("ArrowDown", "ArrowRight", "Space"):
            page.keyboard.press(key)
        expect("painting from the keyboard", page.evaluate(LIT, "#FF0000"), "1")
        page.click("[data-layout=wave]")
        page.wait_for_timeout(700)
        hue = "() => document.querySelector('.key').style.getPropertyValue('--c')"
        before = page.evaluate(hue)
        page.wait_for_timeout(200)
        expect("Rainbow wave moves", page.evaluate(hue) != before)
        page.evaluate("scrollTo({top: 1e6, behavior: 'instant'})")
        page.wait_for_timeout(300)
        before = page.evaluate(hue)
        page.wait_for_timeout(200)
        expect("Rainbow wave stops off screen", page.evaluate(hue) == before)

        page.goto(base + "legion/install.html")
        page.locator(".cmd button").first.click()
        page.wait_for_function("document.querySelector('.cmd button').textContent === 'Copied'")
        expect("Copy copies the whole command", page.evaluate("navigator.clipboard.readText()").endswith("Install-LegionDynamicLighting.ps1 -CheckOnly"))

        # A paused background stays paused on the next page.
        place = "() => getComputedStyle(document.querySelector('.lamps i')).transform"
        before = page.evaluate(place)
        page.wait_for_timeout(300)
        expect("the background moves", page.evaluate(place) != before)
        page.click(".still")
        page.goto(base + "legion/keyboards.html")
        before = page.evaluate(place)
        page.wait_for_timeout(300)
        expect("the background stays paused", (page.evaluate(place) == before, page.inner_text(".still")), (True, "Move the background"))
        page.click(".still")

        page.goto(base + "legion/troubleshooting.html")
        answer = page.locator("details").first
        answer.locator("summary").click()
        page.wait_for_timeout(60)
        part = answer.bounding_box()["height"]
        page.wait_for_timeout(500)
        expect("answers open smoothly", 0 < part < answer.bounding_box()["height"])

        # A page change keeps the keyboard in place; count what the browser animates between them.
        page.goto(base)
        page.evaluate("addEventListener('pageswap', e => sessionStorage.moved = !!e.viewTransition)")
        page.click("[data-word=LegionDynamicLighting]")
        page.wait_for_url("**/legion/index.html")
        expect("pages cross-fade", page.evaluate("sessionStorage.moved"), "true")
        context.close()

        context = open_context(viewport=DESKTOP, reduced_motion="reduce")
        page = context.new_page()
        page.goto(base + "legion/index.html")
        page.click("[data-layout=wave]")
        page.wait_for_timeout(600)
        before = page.evaluate(hue)
        page.wait_for_timeout(200)
        expect("nothing moves with animations off", (page.evaluate(hue) == before, page.evaluate(ANIMATED)), (True, 0))
        context.close()

        # A mid-range phone: a small screen and a processor four times slower.
        context = open_context(viewport=PHONE)
        page = context.new_page()
        page.goto(base + "legion/index.html")
        context.new_cdp_session(page).send("Emulation.setCPUThrottlingRate", {"rate": 4})
        frames = """name => new Promise(done => {
            document.querySelector(`[data-layout=${name}]`).click();
            const times = [];
            const tick = now => { times.push(now); now - times[0] < 1500 ? requestAnimationFrame(tick) : done(times.slice(1).map((t, i) => t - times[i])); };
            requestAnimationFrame(tick);
        })"""
        for layout in ("sunset", "wave"):
            gaps = sorted(page.evaluate(frames, layout))
            print(f"{layout} on a slow phone: {1000 * len(gaps) / sum(gaps):.0f} frames a second, slowest 5% {gaps[int(len(gaps) * .95)]:.0f} ms")
            expect(f"{layout} stays above 20 frames a second", 1000 * len(gaps) / sum(gaps) > 20)
        browser.close()
    print(*problems, sep="\n")
    print(f"{checks} browser checks, {len(problems)} problems")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
