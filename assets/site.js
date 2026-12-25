// The keyboard drawing (a UK Legion 7 16IAX7), its layouts and painting, search, the picture viewer, and small helpers.
"use strict";

// Each key: its label, its name, and the rectangles it covers as [x, y, width, height] in key widths.
const KEYS=[
  {"l":"Esc","k":"Escape","p":[[0,0,0.975,0.75]]},
  {"l":"F1","k":"F1","p":[[0.975,0,0.935,0.75]]},
  {"l":"F2","k":"F2","p":[[1.91,0,0.935,0.75]]},
  {"l":"F3","k":"F3","p":[[2.845,0,0.935,0.75]]},
  {"l":"F4","k":"F4","p":[[3.78,0,0.935,0.75]]},
  {"l":"F5","k":"F5","p":[[4.715,0,0.935,0.75]]},
  {"l":"F6","k":"F6","p":[[5.65,0,0.935,0.75]]},
  {"l":"F7","k":"F7","p":[[6.585,0,0.935,0.75]]},
  {"l":"F8","k":"F8","p":[[7.52,0,0.935,0.75]]},
  {"l":"F9","k":"F9","p":[[8.455,0,0.935,0.75]]},
  {"l":"F10","k":"F10","p":[[9.39,0,0.935,0.75]]},
  {"l":"F11","k":"F11","p":[[10.325,0,0.935,0.75]]},
  {"l":"F12","k":"F12","p":[[11.26,0,0.935,0.75]]},
  {"l":"Ins","k":"Insert","p":[[12.195,0,0.935,0.75]]},
  {"l":"PrtSc","k":"PrintScreen","p":[[13.13,0,0.935,0.75]]},
  {"l":"Del","k":"Delete","p":[[14.065,0,0.935,0.75]]},
  {"l":"Home","k":"Home","p":[[15.5,0,1,0.75]]},
  {"l":"End","k":"End","p":[[16.5,0,1,0.75]]},
  {"l":"PgUp","k":"PageUp","p":[[17.5,0,1,0.75]]},
  {"l":"PgDn","k":"PageDown","p":[[18.5,0,1,0.75]]},
  {"l":"`","k":"Oem8","p":[[0,1,1,1]]},
  {"l":"1","k":"1","p":[[1,1,1,1]]},
  {"l":"2","k":"2","p":[[2,1,1,1]]},
  {"l":"3","k":"3","p":[[3,1,1,1]]},
  {"l":"4","k":"4","p":[[4,1,1,1]]},
  {"l":"5","k":"5","p":[[5,1,1,1]]},
  {"l":"6","k":"6","p":[[6,1,1,1]]},
  {"l":"7","k":"7","p":[[7,1,1,1]]},
  {"l":"8","k":"8","p":[[8,1,1,1]]},
  {"l":"9","k":"9","p":[[9,1,1,1]]},
  {"l":"0","k":"0","p":[[10,1,1,1]]},
  {"l":"-","k":"OemMinus","p":[[11,1,1,1]]},
  {"l":"=","k":"OemPlus","p":[[12,1,1,1]]},
  {"l":"Backspace","k":"Backspace","p":[[13,1,2,1]]},
  {"l":"Num","k":"NumLock","p":[[15.5,1,1,1]]},
  {"l":"/","k":"NumDivide","p":[[16.5,1,1,1]]},
  {"l":"*","k":"NumMultiply","p":[[17.5,1,1,1]]},
  {"l":"-","k":"NumSubtract","p":[[18.5,1,1,1]]},
  {"l":"Tab","k":"Tab","p":[[0,2,1.5,1]]},
  {"l":"Q","k":"Q","p":[[1.5,2,1,1]]},
  {"l":"W","k":"W","p":[[2.5,2,1,1]]},
  {"l":"E","k":"E","p":[[3.5,2,1,1]]},
  {"l":"R","k":"R","p":[[4.5,2,1,1]]},
  {"l":"T","k":"T","p":[[5.5,2,1,1]]},
  {"l":"Y","k":"Y","p":[[6.5,2,1,1]]},
  {"l":"U","k":"U","p":[[7.5,2,1,1]]},
  {"l":"I","k":"I","p":[[8.5,2,1,1]]},
  {"l":"O","k":"O","p":[[9.5,2,1,1]]},
  {"l":"P","k":"P","p":[[10.5,2,1,1]]},
  {"l":"[","k":"Oem4","p":[[11.5,2,1,1]]},
  {"l":"]","k":"Oem6","p":[[12.5,2,1,1]]},
  {"l":"Enter","k":"Enter","p":[[13.5,2,1.5,1],[13.75,3,1.25,1]]},
  {"l":"7","k":"Num7","p":[[15.5,2,1,1]]},
  {"l":"8","k":"Num8","p":[[16.5,2,1,1]]},
  {"l":"9","k":"Num9","p":[[17.5,2,1,1]]},
  {"l":"+","k":"NumAdd","p":[[18.5,2,1,2]]},
  {"l":"Caps","k":"CapsLock","p":[[0,3,1.75,1]]},
  {"l":"A","k":"A","p":[[1.75,3,1,1]]},
  {"l":"S","k":"S","p":[[2.75,3,1,1]]},
  {"l":"D","k":"D","p":[[3.75,3,1,1]]},
  {"l":"F","k":"F","p":[[4.75,3,1,1]]},
  {"l":"G","k":"G","p":[[5.75,3,1,1]]},
  {"l":"H","k":"H","p":[[6.75,3,1,1]]},
  {"l":"J","k":"J","p":[[7.75,3,1,1]]},
  {"l":"K","k":"K","p":[[8.75,3,1,1]]},
  {"l":"L","k":"L","p":[[9.75,3,1,1]]},
  {"l":";","k":"Oem1","p":[[10.75,3,1,1]]},
  {"l":"'","k":"Oem3","p":[[11.75,3,1,1]]},
  {"l":"#","k":"Oem7","p":[[12.75,3,1,1]]},
  {"l":"4","k":"Num4","p":[[15.5,3,1,1]]},
  {"l":"5","k":"Num5","p":[[16.5,3,1,1]]},
  {"l":"6","k":"Num6","p":[[17.5,3,1,1]]},
  {"l":"Shift","k":"LeftShift","p":[[0,4,1.25,1]]},
  {"l":"\\","k":"Oem5","p":[[1.25,4,1,1]]},
  {"l":"Z","k":"Z","p":[[2.25,4,1,1]]},
  {"l":"X","k":"X","p":[[3.25,4,1,1]]},
  {"l":"C","k":"C","p":[[4.25,4,1,1]]},
  {"l":"V","k":"V","p":[[5.25,4,1,1]]},
  {"l":"B","k":"B","p":[[6.25,4,1,1]]},
  {"l":"N","k":"N","p":[[7.25,4,1,1]]},
  {"l":"M","k":"M","p":[[8.25,4,1,1]]},
  {"l":",","k":"OemComma","p":[[9.25,4,1,1]]},
  {"l":".","k":"OemPeriod","p":[[10.25,4,1,1]]},
  {"l":"/","k":"Oem2","p":[[11.25,4,1,1]]},
  {"l":"Shift","k":"RightShift","p":[[12.25,4,1.75,1]]},
  {"l":"↑","k":"Up","p":[[14,4,1,1]]},
  {"l":"1","k":"Num1","p":[[15.5,4,1,1]]},
  {"l":"2","k":"Num2","p":[[16.5,4,1,1]]},
  {"l":"3","k":"Num3","p":[[17.5,4,1,1]]},
  {"l":"Enter","k":"Enter","p":[[18.5,4,1,2]]},
  {"l":"Ctrl","k":"LeftCtrl","p":[[0,5,1.25,1]]},
  {"l":"Fn","k":null,"p":[[1.25,5,1,1]]},
  {"l":"Win","k":"LeftWin","p":[[2.25,5,1,1]]},
  {"l":"Alt","k":"LeftAlt","p":[[3.25,5,1.25,1]]},
  {"l":"","k":"Space","p":[[4.5,5,5,1]]},
  {"l":"AltGr","k":"RightAlt","p":[[9.5,5,1.25,1]]},
  {"l":"Ctrl","k":"RightCtrl","p":[[10.75,5,1.25,1]]},
  {"l":"←","k":"Left","p":[[12,5,1,1]]},
  {"l":"↓","k":"Down","p":[[13,5,1,1]]},
  {"l":"→","k":"Right","p":[[14,5,1,1]]},
  {"l":"0","k":"Num0","p":[[15.5,5,2,1]]},
  {"l":".","k":"NumDecimal","p":[[17.5,5,1,1]]},
];

const WIDTH = 19.5, HEIGHT = 6, OFF = "#30333B";
const reduced = matchMedia("(prefers-reduced-motion: reduce)");

function drawKeyboard(deck) {
  const board = deck.querySelector(".keys"), paint = deck.dataset.keyboard === "paint";
  return KEYS.map((key, index) => {
    const x = Math.min(...key.p.map(p => p[0])), y = Math.min(...key.p.map(p => p[1]));
    const w = Math.max(...key.p.map(p => p[0] + p[2])) - x, h = Math.max(...key.p.map(p => p[1] + p[3])) - y;
    const el = document.createElement(paint ? "button" : "div");
    el.className = key.l.length > 1 ? "key word" : "key";
    el.style.cssText = `left:${x / WIDTH * 100}%;top:${y / HEIGHT * 100}%;width:${w / WIDTH * 100}%;height:${h / HEIGHT * 100}%`;
    const cap = document.createElement("i"), label = document.createElement("span");
    label.textContent = key.l;
    if (key.p.length > 1) { // the L-shaped Enter
      cap.style.cssText = "inset:2% 3%;clip-path:polygon(0 0,100% 0,100% 100%,17% 100%,17% 50%,0 50%)";
      label.style.height = "50%";
    }
    el.append(cap, label);
    if (paint) {
      el.type = "button";
      el.tabIndex = index ? -1 : 0;
      el.setAttribute("aria-label", key.k === "Space" ? "Space" : (key.k?.startsWith("Num") ? "Numpad " : "") + key.l);
    }
    board.append(el);
    return { key, el, x: x + w / 2, y: y + h / 2 };
  });
}

const light = (key, colour) => key.el.style.setProperty("--c", colour);
// A key goes down and comes back up.
function press(key, delay) {
  if (reduced.matches) return;
  key.el.firstChild.animate([{ transform: "none" }, { transform: "translateY(6%) scale(.86)", offset: 0.4 }, { transform: "none" }], { duration: 260, delay, easing: "ease-out" });
}
// Keys further to the right change later, so a layout sweeps across.
const sweep = (keys, on) => keys.forEach(k => k.el.style.setProperty("--wait", on ? `${Math.round(k.x * 9)}ms` : "0s"));

function lightZones(deck, vents, logo, bar) {
  for (const zone of deck.querySelectorAll(".zone")) zone.style.setProperty("--c", zone.classList.contains("logo") ? logo : vents);
  // Set where it is used rather than on the page, so Rainbow wave restyles only these.
  deck.style.setProperty("--bar", bar);
  document.querySelector(".lamps").style.setProperty("--bar", bar);
}

// Front page: spell the project being pointed at.
function spelling(deck, keys) {
  let timers = [];
  const spell = (word, colour) => {
    timers.forEach(clearTimeout);
    timers = [];
    const letters = [...new Set(word.toUpperCase().replace(/[^A-Z]/g, ""))];
    for (const k of keys) {
      const place = letters.indexOf(k.key.k);
      k.el.style.setProperty("--wait", place < 0 ? "0s" : `${place * 45}ms`);
      light(k, place < 0 ? OFF : colour);
      if (place >= 0) press(k, place * 45);
    }
    lightZones(deck, colour, colour, colour);
  };
  const rest = () => spell("hemiipatu", "#00DCC8");
  // Starting up: a ring of light crosses the keys, then the name is typed.
  const start = () => {
    const word = "HEMIIPATU", colour = "#00DCC8";
    const ring = on => {
      for (const k of keys) {
        k.el.style.setProperty("--wait", `${Math.round(Math.hypot(k.x - WIDTH / 2, (k.y - HEIGHT / 2) * 1.6) * 55)}ms`);
        light(k, on ? "#00B8A8" : OFF);
      }
    };
    lightZones(deck, colour, colour, colour);
    ring(false);
    timers = [setTimeout(ring, 250, true), setTimeout(ring, 640, false)];
    [...word].forEach((letter, index) => timers.push(setTimeout(() => {
      const k = keys.find(key => key.key.k === letter);
      k.el.style.setProperty("--wait", "0s");
      light(k, colour);
      press(k, 0);
    }, 1500 + index * 110)));
  };
  const list = document.querySelector(".projects");
  for (const project of list.querySelectorAll(".project")) {
    const show = () => spell(project.dataset.word, project.dataset.colour);
    project.addEventListener("mouseenter", show);
    project.addEventListener("focus", show);
  }
  list.addEventListener("mouseleave", rest);
  list.addEventListener("focusout", event => { if (!list.contains(event.relatedTarget)) rest(); });
  if (reduced.matches) rest(); else start();
}

// Overview page: layouts and painting.
function painting(deck, keys) {
  const board = deck.querySelector(".keys");
  const SHOOTER = { "#FFFFFF": ["W", "A", "S", "D"], "#FF0000": ["1", "2", "3", "4", "5"], "#FFAA00": ["Q", "E", "R", "F", "G", "C", "V"], "#00DCC8": ["LeftShift", "LeftCtrl", "Space"] };
  const SUNSET = ["#FFAA00", "#FF3C00", "#FF0066", "#6500FF"];
  const mix = (a, b, t) => "#" + [1, 3, 5].map(i => Math.round(parseInt(a.slice(i, i + 2), 16) * (1 - t) + parseInt(b.slice(i, i + 2), 16) * t).toString(16).padStart(2, "0")).join("");
  const sunset = x => { const t = Math.min(0.999, x / WIDTH) * 3, i = Math.floor(t); return mix(SUNSET[i], SUNSET[i + 1], t - i); };
  const rainbow = turn => {
    const hue = x => `hsl(${Math.round(((x / WIDTH * 360 - turn) % 360 + 360) % 360)} 100% 50%)`;
    for (const k of keys) light(k, hue(k.x));
    lightZones(deck, hue(2), hue(WIDTH / 2), hue(WIDTH / 2));
  };

  // Rainbow wave: the only thing that loops. It stops when off screen or when animations are off.
  let current = "", visible = true, frame = 0, turn = 0, last = 0;
  const step = now => {
    turn += Math.min(now - last, 100) / 14;
    last = now;
    rainbow(turn);
    frame = requestAnimationFrame(step);
  };
  const run = () => {
    cancelAnimationFrame(frame);
    const live = current === "wave" && visible && !reduced.matches;
    deck.classList.toggle("live", live);
    if (live) { last = performance.now(); frame = requestAnimationFrame(step); }
  };
  new IntersectionObserver(entries => { visible = entries.at(-1).isIntersecting; run(); }).observe(deck);
  reduced.addEventListener("change", run);

  const layouts = {
    idle() { keys.forEach(k => light(k, "#B700D6")); lightZones(deck, "#B700D6", "#B700D6", "#B700D6"); },
    shooter() {
      for (const k of keys) light(k, Object.keys(SHOOTER).find(c => SHOOTER[c].includes(k.key.k)) || "#2A0060");
      lightZones(deck, "#FF3C00", "#FF3C00", "#FF3C00");
    },
    sunset() { keys.forEach(k => light(k, sunset(k.x))); lightZones(deck, SUNSET[0], SUNSET[1], SUNSET[2]); },
    wave() { rainbow(turn); },
  };
  const picks = [...document.querySelectorAll("[data-layout]")], swatches = [...document.querySelectorAll(".sw")];
  const mark = (buttons, chosen) => buttons.forEach(b => b.setAttribute("aria-pressed", b === chosen));
  let colour = "#00DCC8", settle = 0;
  const choose = button => {
    clearTimeout(settle);
    current = button.dataset.layout;
    deck.classList.remove("live");
    cancelAnimationFrame(frame);
    sweep(keys, true);
    layouts[current]();
    mark(picks, button);
    // Let the sweep finish before the wave starts moving.
    settle = setTimeout(run, reduced.matches ? 0 : 460);
  };
  picks.forEach(b => b.addEventListener("click", () => choose(b)));
  swatches.forEach(b => b.addEventListener("click", () => { colour = b.dataset.colour; mark(swatches, b); }));

  const dab = el => {
    const key = keys.find(k => k.el === el);
    if (!key) return;
    clearTimeout(settle);
    current = "";
    run();
    mark(picks, null);
    sweep(keys, false);
    light(key, colour);
    el.classList.remove("dab");
    requestAnimationFrame(() => el.classList.add("dab"));
  };
  let down = false, dragged = false;
  board.addEventListener("pointerdown", event => {
    if (event.pointerType !== "mouse" || event.button) return;
    down = dragged = true;
    dab(event.target.closest(".key"));
  });
  board.addEventListener("pointerover", event => { if (down) dab(event.target.closest(".key")); });
  addEventListener("pointerup", () => { down = false; });
  addEventListener("blur", () => { down = false; });
  // Touch and the keyboard paint on click; the mouse already has.
  board.addEventListener("click", event => { if (!dragged) dab(event.target.closest(".key")); dragged = false; });
  board.addEventListener("keydown", event => {
    const way = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[event.key];
    const from = keys.find(k => k.el === document.activeElement);
    if (!way || !from) return;
    event.preventDefault();
    let best = null, score = Infinity;
    for (const k of keys) {
      const dx = k.x - from.x, dy = k.y - from.y;
      const along = dx * way[0] + dy * way[1], off = Math.abs(dx * way[1]) + Math.abs(dy * way[0]);
      if (k === from || along < 0.3 || off > along * (way[1] ? 3 : 1)) continue;
      if (along + off * 2 < score) { score = along + off * 2; best = k; }
    }
    if (best) { from.el.tabIndex = -1; best.el.tabIndex = 0; best.el.focus(); }
  });
  choose(picks[0]);
}

// The background keeps its place from page to page, and can be paused.
// 110112 seconds is when all three pools are back where they started.
document.querySelector(".lamps").style.setProperty("--phase", `${-(Date.now() / 1000 % 110112)}s`);
const still = document.querySelector(".still");
const remembered = () => { try { return localStorage.getItem("background") === "paused"; } catch { return false; } };
const pause = paused => {
  document.documentElement.classList.toggle("paused", paused);
  still.textContent = paused ? "Move the background" : "Pause the background";
};
still.hidden = false;
pause(remembered());
still.addEventListener("click", () => {
  const paused = !document.documentElement.classList.contains("paused");
  pause(paused);
  try { localStorage.setItem("background", paused ? "paused" : "moving"); } catch { /* it still pauses on this page */ }
});

// The keys near the mouse light up. It trails a little, and stops once it has caught up.
const torch = document.querySelector(".torch");
if (matchMedia("(hover: hover)").matches) {
  const glow = torch.firstChild, at = { x: 0, y: 0 }, to = { x: 0, y: 0 };
  let moving = 0;
  const follow = () => {
    at.x += (to.x - at.x) * 0.16;
    at.y += (to.y - at.y) * 0.16;
    glow.style.transform = `translate(${at.x.toFixed(1)}px,${at.y.toFixed(1)}px)`;
    moving = Math.abs(to.x - at.x) + Math.abs(to.y - at.y) > 0.5 ? requestAnimationFrame(follow) : 0;
  };
  addEventListener("pointermove", event => {
    if (event.pointerType !== "mouse" || reduced.matches) return;
    to.x = event.clientX;
    to.y = event.clientY;
    if (!torch.classList.contains("on")) { at.x = to.x; at.y = to.y; torch.classList.add("on"); }
    if (!moving) moving = requestAnimationFrame(follow);
  }, { passive: true });
  document.documentElement.addEventListener("mouseleave", () => torch.classList.remove("on"));
}

// The contents list marks the part being read.
const contents = [...document.querySelectorAll(".toc a")];
if (contents.length) {
  const parts = contents.map(link => document.getElementById(decodeURIComponent(link.hash.slice(1))));
  const mark = () => {
    const end = scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
    const now = end ? parts.length - 1 : parts.findLastIndex(part => part.getBoundingClientRect().top < innerHeight * 0.3);
    contents.forEach((link, index) => index === now ? link.setAttribute("aria-current", "true") : link.removeAttribute("aria-current"));
  };
  addEventListener("scroll", mark, { passive: true });
  addEventListener("resize", mark);
  mark();
}

const deck = document.querySelector(".deck");
if (deck) {
  const keys = drawKeyboard(deck);
  if (deck.dataset.keyboard === "spell") spelling(deck, keys);
  if (deck.dataset.keyboard === "paint") painting(deck, keys);
  if (deck.dataset.keyboard === "lost") {
    for (const k of keys) light(k, ["4", "0"].includes(k.key.k) ? "#FF3C00" : OFF);
    lightZones(deck, "#FF3C00", "#FF3C00", "#FF3C00");
  }
}

for (const button of document.querySelectorAll(".cmd button")) {
  button.addEventListener("click", async () => {
    const code = button.parentNode.querySelector("pre");
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "Copied";
    } catch { // no clipboard access: select it, ready for Ctrl+C
      getSelection().selectAllChildren(code);
      button.textContent = "Selected";
    }
    setTimeout(() => { button.textContent = "Copy"; }, 1800);
  });
}

// A link to a troubleshooting answer opens it.
const openAnswer = () => {
  const answer = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (answer?.tagName === "DETAILS") answer.open = true;
};
addEventListener("hashchange", openAnswer);
openAnswer();

// ---- Light or dark: dark unless the visitor chooses otherwise. The page's head applies it before drawing. ----
const theme = document.querySelector(".theme"), daylight = matchMedia("(prefers-color-scheme: light)");
const chosenTheme = () => { try { return localStorage.getItem("theme") || "dark"; } catch { return document.documentElement.dataset.theme; } };
const showTheme = pick => {
  document.documentElement.dataset.theme = pick === "auto" ? (daylight.matches ? "light" : "dark") : pick;
  for (const button of theme.children) button.setAttribute("aria-pressed", button.dataset.themePick === pick);
};
// Changes made by a visitor fade or grow; without support, or with animations off, they are immediate.
const animated = change => {
  if (reduced.matches || !document.startViewTransition) { change(); return Promise.resolve(); }
  const transition = document.startViewTransition(change);
  transition.ready.catch(() => {}); // skipped, for example in a background tab
  return transition.finished.catch(() => {});
};
theme.hidden = false;
showTheme(chosenTheme());
daylight.addEventListener("change", () => showTheme(chosenTheme()));
theme.addEventListener("click", event => {
  const pick = event.target.dataset.themePick;
  if (!pick) return;
  try { localStorage.setItem("theme", pick); } catch { /* it still changes on this page */ }
  animated(() => showTheme(pick));
});

// Build elements from names, properties and children. Text is never read as HTML.
const make = (tag, properties = {}, ...children) => {
  const element = Object.assign(document.createElement(tag), properties);
  element.append(...children);
  return element;
};

// ---- Search ----
const SITE = new URL("..", document.querySelector('script[src*="site.js"]').src);
const find = document.querySelector(".find");
let search = null;

function rank(entry, words) {
  let score = 0;
  for (const word of words) {
    const at = entry.heading.indexOf(word);
    if (at >= 0) score += at === 0 || /\W/.test(entry.heading[at - 1]) ? 12 : 6;
    else if (entry.project.includes(word)) score += 5;
    else if (entry.title.includes(word)) score += 3;
    else if (entry.text.includes(word)) score += 1;
    else return 0;
  }
  return score + (entry.heading === words.join(" ") ? 20 : 0);
}

// The part of the text around the first match, with the matches marked.
function excerpt(text, words) {
  const low = text.toLowerCase(), hits = words.map(word => low.indexOf(word)).filter(at => at >= 0);
  const from = hits.length ? Math.max(0, Math.min(...hits) - 50) : 0;
  const start = from ? text.indexOf(" ", from) + 1 : 0;
  const long = start + 150 < text.length, out = make("span");
  const part = text.slice(start, long ? text.lastIndexOf(" ", start + 150) : undefined);
  if (start) out.append("… ");
  const pattern = new RegExp(`(${words.map(word => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})`, "gi");
  part.split(pattern).forEach((piece, index) => out.append(index % 2 ? make("mark", {}, piece) : piece));
  if (long) out.append(" …");
  return out;
}

function makeSearch() {
  const input = make("input", { type: "search", placeholder: "Search the guides", autocomplete: "off", spellcheck: false, enterKeyHint: "go" });
  input.setAttribute("aria-label", "Search the guides");
  const answers = make("div", { className: "answers" }), count = make("p", { role: "status" }), list = make("div");
  answers.append(count, list);
  const shut = make("button", { type: "button", textContent: "Close" });
  const board = document.createElement("div");
  board.className = "deck";
  board.setAttribute("aria-hidden", "true");
  board.innerHTML = '<div class="zones"><div class="zone"></div><div class="zone logo"></div><div class="zone"></div></div><div class="keys"></div><div class="bar"></div>';
  const box = make("dialog", { className: "over-page search" }, make("div", { className: "ask" }, input, shut), board, answers);
  box.setAttribute("aria-label", "Search");
  document.body.append(box);

  const COLOUR = "#00DCC8", keys = drawKeyboard(board);
  board.style.setProperty("--bar", COLOUR);
  board.querySelectorAll(".zone").forEach(zone => zone.style.setProperty("--c", COLOUR));
  keys.forEach(key => light(key, OFF));
  const keyFor = letter => keys.find(({ key }) => letter === " " ? key.k === "Space" : key.l.toLowerCase() === letter);

  let entries = null, failed = false;
  const show = () => {
    const typed = input.value.toLowerCase(), words = typed.split(/\s+/).filter(Boolean);
    const lit = new Set([...typed].map(keyFor));
    keys.forEach(key => light(key, lit.has(key) ? COLOUR : OFF));
    if (!entries) { count.textContent = failed ? "Search could not load. Check your connection, then reload the page." : "Loading…"; return; }
    const found = words.length
      ? entries.map(entry => [rank(entry, words), entry]).filter(([score]) => score).sort((a, b) => b[0] - a[0]).map(([, entry]) => entry)
      : entries.filter(entry => entry.whole);
    const shown = found.slice(0, 12);
    count.textContent = !words.length ? "Projects" : !found.length ? `Nothing matches “${input.value.trim()}”. Try fewer or shorter words.`
      : found.length > shown.length ? `The best ${shown.length} of ${found.length} results` : `${found.length} ${found.length === 1 ? "result" : "results"}`;
    list.replaceChildren(...shown.map(entry => {
      const link = make("a", { href: new URL(entry.url, SITE).href }, make("b", {}, entry.name));
      if (!entry.whole) link.append(make("small", {}, entry.place));
      link.append(words.length ? excerpt(entry.full, words) : make("span", {}, entry.full));
      return link;
    }));
    answers.scrollTop = 0;
  };
  const load = async () => {
    if (entries) return;
    failed = false;
    try {
      const reply = await fetch(new URL("search.json", SITE));
      if (!reply.ok) throw new Error(reply.status);
      entries = (await reply.json()).map(([url, project, title, name, full]) => ({
        url, name, full, whole: name === project, place: name === title ? project : `${project}, ${title}`,
        project: project.toLowerCase(), title: title.toLowerCase(), heading: name.toLowerCase(), text: full.toLowerCase(),
      }));
    } catch { failed = true; }
    show();
  };

  input.addEventListener("input", event => {
    show();
    const key = event.data && keyFor(event.data.at(-1).toLowerCase());
    if (key) press(key, 0);
  });
  shut.addEventListener("click", () => box.close());
  box.addEventListener("click", event => {
    if (event.target === box) box.close();
    if (event.target.closest("a")) { box.close(); setTimeout(openAnswer); }
  });
  box.addEventListener("keydown", event => {
    const links = [...list.children], at = links.indexOf(document.activeElement);
    // Otherwise the first Esc only empties the box.
    if (event.key === "Escape") box.close();
    else if (event.key === "ArrowDown") (links[at + 1] || links[0])?.focus();
    else if (event.key === "ArrowUp") (at > 0 ? links[at - 1] : input).focus();
    else if (event.key === "Enter" && document.activeElement === input) links[0]?.click();
    else return;
    event.preventDefault();
  });
  return () => { box.showModal(); input.select(); show(); load(); };
}
const openSearch = () => {
  if (document.querySelector("dialog[open]")) return;
  search ??= makeSearch();
  search();
};
find.hidden = false;
find.addEventListener("click", openSearch);
addEventListener("keydown", event => {
  const typing = event.target.closest?.("input,textarea,[contenteditable]");
  if ((event.key.toLowerCase() === "k" && (event.ctrlKey || event.metaKey) && !event.altKey && !event.shiftKey) || (event.key === "/" && !typing && !event.ctrlKey && !event.metaKey && !event.altKey)) {
    event.preventDefault();
    openSearch();
  }
});

// ---- Pictures: one opens over the page, with the page's others beside it ----
const shots = [...document.querySelectorAll("main figure>a,.hero>a")];
const visible = link => [...link.querySelectorAll("img")].find(image => image.getClientRects().length) || link.querySelector("img");
let viewer = null;

function makeViewer() {
  const place = make("output"), whole = make("a", { textContent: "Open full size", target: "_blank", rel: "noopener" });
  const back = make("button", { type: "button", className: "step", textContent: "Previous" }), on = make("button", { type: "button", className: "step", textContent: "Next" });
  const shut = make("button", { type: "button", textContent: "Close" }), strip = make("div", { className: "strip" });
  const box = make("dialog", { className: "over-page viewer" }, make("div", { className: "tools" }, place, whole, back, on, shut), strip);
  box.setAttribute("aria-label", "Pictures");
  document.body.append(box);
  let now = 0;
  const image = index => strip.children[index].querySelector("img");
  const mark = index => {
    now = index;
    place.textContent = `${index + 1} of ${shots.length}`;
    whole.href = image(index).src;
    back.disabled = index === 0;
    on.disabled = index === shots.length - 1;
  };
  const go = (index, smooth) => {
    if (index < 0 || index >= shots.length) return;
    strip.scrollTo({ left: index * strip.clientWidth, behavior: smooth && !reduced.matches ? "smooth" : "instant" });
    mark(index);
  };
  strip.addEventListener("scrollend", () => mark(Math.round(strip.scrollLeft / strip.clientWidth)));
  addEventListener("resize", () => { if (box.open) go(now, false); });
  // The picture on the page and the one in the viewer share a name, so one grows into the other.
  const swap = async (from, to, change) => {
    from.style.viewTransitionName = "opened";
    await animated(async () => {
      from.style.viewTransitionName = "";
      await change();
      to().style.viewTransitionName = "opened";
    });
    to().style.viewTransitionName = "";
  };
  const close = () => {
    const thumb = visible(shots[now]);
    return swap(image(now), () => thumb, () => { thumb.scrollIntoView({ block: "nearest", behavior: "instant" }); box.close(); shots[now].focus({ preventScroll: true }); });
  };
  back.addEventListener("click", () => go(now - 1, true));
  on.addEventListener("click", () => go(now + 1, true));
  shut.addEventListener("click", close);
  box.addEventListener("cancel", event => { event.preventDefault(); close(); });
  strip.addEventListener("click", event => { if (event.target.tagName !== "IMG") close(); });
  box.addEventListener("keydown", event => {
    const way = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (way) { event.preventDefault(); go(now + way, true); }
  });
  return index => {
    strip.replaceChildren(...shots.map(link => {
      const from = visible(link), caption = link.parentNode.querySelector("figcaption")?.textContent || from.alt;
      return make("figure", {}, make("img", { loading: "lazy", width: from.getAttribute("width"), height: from.getAttribute("height"), alt: from.alt, src: from.src }), make("figcaption", {}, caption));
    }));
    swap(visible(shots[index]), () => image(index), async () => {
      box.showModal();
      go(index, false);
      shut.focus();
      image(index).loading = "eager";
      await Promise.race([image(index).decode().catch(() => {}), new Promise(done => setTimeout(done, 600))]);
    });
  };
}
shots.forEach((link, index) => link.addEventListener("click", event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return; // a new tab or window
  event.preventDefault();
  viewer ??= makeViewer();
  viewer(index);
}));
