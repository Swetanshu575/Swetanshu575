"""Draws the project cards (pixel art plus a run graph) and the smooth performance panels."""

from __future__ import annotations

from datetime import datetime
from html import escape

import sprites
from pixel import Layer
from smooth import Canvas

W = 396
STATES = {"success": ("good", "Tests pass"), "failure": ("bad", "Tests fail")}


def status(ci: dict, repo: str) -> tuple[str, str, str]:
    """State, theme colour and label for a repository's latest test run."""
    run = ci.get(repo)
    if not run:
        return "none", "wait", ""
    state = run["conclusion"]
    color, label = STATES.get(state, ("wait", state.replace("_", " ").capitalize()))
    day = datetime.fromisoformat(run["finished"].replace("Z", "+00:00"))
    return state, color, f"{label} · {day.day} {day:%b}"


def card(p: dict, ci: dict, theme: str) -> str:
    c = Canvas(W, 210, theme)
    t, (deep, bright) = c.t, c.t[p["hue"]]

    # Pixel scene and pixel title.
    c.add(f'<rect x="16" y="16" width="64" height="64" rx="9" fill="{sprites.NIGHT}"/>')
    scene = "".join(layer.svg() for layer in sprites.ART[p["art"]]())
    c.defs.append('<clipPath id="tile"><rect x="16" y="16" width="64" height="64" rx="9"/></clipPath>')
    c.add(f'<g clip-path="url(#tile)"><g shape-rendering="crispEdges" transform="translate(16 16) scale(4)">{scene}</g></g>')
    title = Layer().text(0, 0, p["name"], t["ink"]).svg()
    c.add(f'<g shape-rendering="crispEdges" transform="translate(94 18) scale(2)">{title}</g>')
    for i, line in enumerate(p["text"]):
        c.text(94, 54 + i * 18, line, 13.5, t["soft"])

    # Run graph: four stages light up one after another, then the run repeats.
    n, bw, bh, top = len(p["steps"]), 78, 54, 96
    gap = (W - 32 - n * bw) / (n - 1)
    cycle = 9
    mid = top + bh / 2
    for i in range(n - 1):
        x1, x2 = 16 + i * (bw + gap) + bw, 16 + (i + 1) * (bw + gap)
        d = f'd="M{x1:.1f} {mid}H{x2:.1f}" pathLength="10" stroke-width="2.5" fill="none"'
        c.add(f'<path {d} stroke="{t["edge"]}"/><path class="wire w{i}" {d} stroke="{bright}" stroke-dasharray="10 20"/>')
    for i, step in enumerate(p["steps"]):
        x = 16 + i * (bw + gap)
        cx = x + bw / 2
        c.add(f'<rect x="{x:.1f}" y="{top}" width="{bw}" height="{bh}" rx="9" fill="{t["inner"]}" stroke="{t["edge"]}"/>')
        c.add(f'<rect class="done d{i}" x="{x:.1f}" y="{top}" width="{bw}" height="{bh}" rx="9" fill="none" stroke="{deep}" stroke-width="1.5"/>')
        c.add(f'<circle cx="{cx:.1f}" cy="{top + 19}" r="7.5" fill="none" stroke="{t["track"]}" stroke-width="2.5"/>')
        c.add(f'<g class="busy b{i}"><circle class="spin" style="transform-origin:{cx:.1f}px {top + 19}px" cx="{cx:.1f}" cy="{top + 19}" r="7.5" '
              f'fill="none" stroke="{bright}" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="14 40"/></g>')
        c.add(f'<g class="done d{i}">{c.tick(round(cx, 1), top + 19, 8.75, bright)}</g>')
        c.text(cx, top + 44, step, 12.5, t["ink"], anchor="middle")

    css = "@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin .9s linear infinite}.busy{opacity:0}"
    for i in range(n):
        s, e = 4 + i * 15, 13 + i * 15  # percent of the cycle when this stage starts and finishes
        css += (f".b{i}{{animation:b{i} {cycle}s linear infinite}}@keyframes b{i}{{0%,{s}%{{opacity:0}}{s + 1}%,{e - 1}%{{opacity:1}}{e}%,100%{{opacity:0}}}}"
                f".d{i}{{animation:d{i} {cycle}s ease-out infinite}}@keyframes d{i}{{0%,{e - 1}%{{opacity:0}}{e + 1}%,96%{{opacity:1}}100%{{opacity:0}}}}")
        if i < n - 1:
            css += (f".w{i}{{animation:w{i} {cycle}s ease-in-out infinite}}@keyframes w{i}{{0%,{e}%{{stroke-dashoffset:10;opacity:1}}"
                    f"{e + 6}%,96%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}}}")
    c.css = css + sprites.CSS

    # Footer: tools on the left, the real state of the repository's tests on the right.
    c.add(f'<path d="M16 168H{W - 16}" stroke="{t["edge"]}"/>')
    c.text(16, 192, p["stack"], 12.5, t["soft"])
    state, color, label = status(ci, p["repo"])
    if label:
        c.text(W - 16, 192, label, 12.5, t["ink"], anchor="end")
        c.add(c.tick(W - 28 - c.measure(label, 12.5), 187.5, 6.5, t[color], state))
    return c.svg(p["name"], f'{" ".join(p["text"])}. Stages: {", ".join(p["steps"])}. Built with {p["stack"]}. {label}')


def picture(url: str, name: str, alt: str) -> str:
    """A linked image for the README that follows the reader's light or dark theme."""
    return (f'<a href="{url}"><picture><source media="(prefers-color-scheme: light)" srcset="assets/{name}-light.svg">'
            f'<img src="assets/{name}-dark.svg" width="{W}" alt="{escape(alt)}"></picture></a>')


def spoken(p: dict) -> str:
    """The numbers of a panel as one sentence."""
    if p["kind"] == "pairs":
        a, b = (name.lower() for name in p["legend"])
        said = [f"{label}: {before} {a}, {after} {b}" for label, _, _, _, before, after in p["rows"]]
    else:
        said = [f"{label} {shown}" for label, _, _, shown in p["rows"]]
    return f'{p["note"]}. {"; ".join(said)}.' + (f' {p["foot"]}' if "foot" in p else "")


def heading(c: Canvas, title: str, note: str) -> None:
    c.text(20, 34, title, 18, c.t["ink"], 600)
    c.text(20, 54, note, 12.5, c.t["soft"])


def panel(p: dict, theme: str) -> str:
    c = Canvas(W, 244, theme)
    t = c.t
    heading(c, p["title"], p["note"])
    left, width = 20, W - 40

    if p["kind"] == "gauges":
        for i, (label, value, top, shown) in enumerate(p["rows"]):
            cx = left + width * (2 * i + 1) / 6
            c.gauge(cx, 128, 42, value / top, c.gradient(p["hue"], cx - 42, cx + 42), delay=i * 0.25)
            c.text(cx, 134.5, shown, 18, t["ink"], 600, "middle")
            c.text(cx, 183, label, 13, t["ink"], anchor="middle")
        c.text(W / 2, 220, p["foot"], 12.5, t["soft"], anchor="middle")

    elif p["kind"] == "bars":
        paint = c.gradient(p["hue"], left, left + width)
        pitch = 156 / len(p["rows"])
        for i, (label, value, top, shown) in enumerate(p["rows"]):
            y = 70 + pitch * i + pitch / 2
            c.text(left, y - 4, label, 13, t["ink"])
            c.text(left + width, y - 4, shown, 15, t["ink"], 600, "end")
            c.bar(left, y + 10, width, value / top, paint, 10, i * 0.25)

    else:  # pairs
        num = 62  # room for the value at the end of each bar
        paint = c.gradient(p["hue"], left, left + width - num)
        pitch = 147 / len(p["rows"])
        for i, (label, before, after, top, b_shown, a_shown) in enumerate(p["rows"]):
            y = 65 + pitch * i + (pitch - 42) / 2
            c.text(left, y + 10, label, 13, t["ink"])
            c.bar(left, y + 21, width - num, before / top, t["plain"], 7, i * 0.25, sheen=False)
            c.bar(left, y + 36, width - num, after / top, paint, 7, i * 0.25 + 0.35)
            c.text(left + width, y + 25, b_shown, 12.5, t["soft"], anchor="end")
            c.text(left + width, y + 40.5, a_shown, 13, t["ink"], 600, "end")
        x = left
        for name, color in zip(p["legend"], (t["plain"], paint)):
            fill = color if not color.startswith("url") else t[p["hue"]][0]
            c.add(f'<rect x="{x:.1f}" y="220" width="16" height="7" rx="3.5" fill="{fill}"/>')
            c.text(x + 22, 228, name, 12.5, t["soft"])
            x += 40 + c.measure(name, 12.5)
    return c.svg(f'{p["title"]} results', spoken(p))


def health(repos: list[str], ci: dict, theme: str) -> str:
    """How many repositories passed their latest test run."""
    c = Canvas(W, 244, theme)
    t = c.t
    states = [ci.get(repo, {}).get("conclusion", "none") for repo in repos]
    passing, known = states.count("success"), len(repos) - states.count("none")
    heading(c, "Tests across my projects", "Latest GitHub Actions run of each repository")
    shown = f"{passing}/{len(repos)}" if known else "–"
    c.gauge(84, 144, 50, passing / len(repos), c.gradient("mint", 36, 132), 11)
    c.text(84, 152, shown, 23, t["ink"], 600, "middle")
    c.text(84, 192, "passing", 13, t["soft"], anchor="middle")
    for i, state in enumerate(states):
        x, y = 184 + (i % 6) * 34, 104 + (i // 6) * 36
        color = t[STATES[state][0] if state in STATES else "wait"]
        c.add(f'<g class="pop" style="animation-delay:{i * 0.12:.2f}s">{c.tick(x, y, 11, color, state)}</g>')
    checked = ci.get("checked")
    if checked:
        day = datetime.fromisoformat(checked)
        c.text(173, 220, f"Checked {day.day} {day:%B %Y}", 12.5, t["soft"])
    c.css += ".pop{animation:pop 4.2s ease-in-out infinite}@keyframes pop{0%,12%,100%{opacity:1}6%{opacity:.45}}"
    return c.svg("Tests across my projects", f"{shown} repositories passed their latest test run.")
