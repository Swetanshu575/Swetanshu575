"""Smooth SVG drawing: outlined text, soft bars and round meters, in a light and a dark theme.

Letters are drawn as outlines, so the page looks the same on every phone and computer. The
shapes in fonts/outlines.json come from the Mona Sans project (SIL Open Font License, see fonts/OFL.txt).
"""

from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path

GLYPHS = json.loads((Path(__file__).parent / "fonts" / "outlines.json").read_text())

THEMES = {
    "dark": dict(card="#0d1420", edge="#2a3648", inner="#151f30", ink="#f0f3f8", soft="#9fb0c6", track="#223047",
                 plain="#7488a5", good="#3fb950", bad="#f85149", wait="#8b98ab", tile="#152036", sheen="#ffffff",
                 amber=("#e8912a", "#ffc766"), mint=("#2fae83", "#74e6ba"),
                 coral=("#ef5a48", "#ff9a7d"), sky=("#3b8bf0", "#7cc4ff")),
    "light": dict(card="#ffffff", edge="#d3dae4", inner="#f3f6fa", ink="#1b2433", soft="#56647a", track="#e3e9f1",
                  plain="#8a99ae", good="#1a7f37", bad="#cf222e", wait="#6b7789", tile="#152036", sheen="#ffffff",
                  amber=("#b86a00", "#dd8f16"), mint=("#0b7a57", "#1da379"),
                  coral=("#c93a28", "#e8644c"), sky=("#1a62c9", "#3c8bea")),
}

CSS = (
    # A meter fills, rests at its value for most of the cycle, then starts again.
    ".fill{animation:fill 14s cubic-bezier(.2,.75,.2,1) infinite both}"
    "@keyframes fill{0%{stroke-dashoffset:var(--v);opacity:0}1%{opacity:1}14%,97%{stroke-dashoffset:0;opacity:1}"
    "100%{stroke-dashoffset:0;opacity:0}}"
    # A soft highlight glides along the filled part only.
    ".sheen{opacity:0;animation:sheen 7s ease-in-out infinite}"
    "@keyframes sheen{0%,32%{stroke-dashoffset:0;opacity:0}40%{opacity:.5}58%{opacity:.5}"
    "66%,100%{stroke-dashoffset:var(--e);opacity:0}}"
)


class Canvas:
    def __init__(self, width: int, height: int, theme: str) -> None:
        self.w, self.h, self.t = width, height, THEMES[theme]
        self.body: list[str] = []
        self.used: dict[str, str] = {}
        self.defs: list[str] = []
        self.css = CSS

    def add(self, markup: str) -> None:
        self.body.append(markup)

    def measure(self, value: str, size: float, weight: int = 400) -> float:
        return sum(GLYPHS[str(weight)][ch][0] for ch in value) * size / 1000

    def text(self, x: float, y: float, value: str, size: float, color: str, weight: int = 400, anchor: str = "start") -> None:
        """Draw text with its baseline at y."""
        table = GLYPHS[str(weight)]
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * self.measure(value, size, weight)
        parts, pen = [], 0
        for ch in value:
            advance, outline = table[ch]
            if outline:
                key = f"g{weight // 100}{ord(ch):x}"
                self.used.setdefault(key, f'<path id="{key}" d="{outline}"/>')
                parts.append(f'<use href="#{key}" x="{pen}"/>' if pen else f'<use href="#{key}"/>')
            pen += advance
        self.add(f'<g fill="{color}" transform="translate({x:.1f} {y:g}) scale({size / 1000:g})">{"".join(parts)}</g>')

    def gradient(self, hue: str, x1: float, x2: float) -> str:
        key = f"{hue}{round(x1)}"
        a, b = self.t[hue]
        self.defs.append(f'<linearGradient id="{key}" gradientUnits="userSpaceOnUse" x1="{x1:g}" y1="0" x2="{x2:g}" y2="0">'
                         f'<stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
        return f"url(#{key})"

    def _meter(self, d: str, share: float, stroke: str, width: float, delay: float, sheen: bool = True) -> None:
        v = max(0.0, min(1.0, share)) * 100
        base = f'd="{d}" fill="none" stroke-linecap="round" stroke-width="{width:g}" pathLength="100"'
        self.add(f'<path {base} stroke="{self.t["track"]}"/>')
        if v <= 0:
            return
        self.add(f'<path class="fill" {base} stroke="{stroke}" stroke-dasharray="{v:g} 300" '
                 f'style="--v:{v:g};animation-delay:{delay:g}s"/>')
        if sheen and v > 14:
            thin = base.replace(f'stroke-width="{width:g}"', f'stroke-width="{width * .3:.1f}"')
            self.add(f'<path class="sheen" {thin} stroke="{self.t["sheen"]}" stroke-dasharray="7 300" '
                     f'style="--e:{7 - v:g};animation-delay:{delay:g}s"/>')

    def bar(self, x: float, y: float, w: float, share: float, stroke: str, thick: float = 8, delay: float = 0, sheen: bool = True) -> None:
        # The rounded ends add half the thickness at each side, so the line is drawn shorter by that much.
        r = thick / 2
        self._meter(f"M{x + r:g} {y:g}H{x + w - r:g}", share, stroke, thick, delay, sheen)

    def gauge(self, cx: float, cy: float, r: float, share: float, stroke: str, thick: float = 9, delay: float = 0) -> None:
        """A 270 degree meter, open at the bottom."""
        dx = r * math.sin(math.radians(45))
        self._meter(f"M{cx - dx:.2f} {cy + dx:.2f}A{r:g} {r:g} 0 1 1 {cx + dx:.2f} {cy + dx:.2f}", share, stroke, thick, delay)

    def tick(self, cx: float, cy: float, r: float, color: str, state: str = "success") -> str:
        """Status mark: a tick, a cross or a dash, so it never depends on colour alone."""
        mark = {"success": f"M{-.42 * r:.2f} {.04 * r:.2f}l{.3 * r:.2f} {.3 * r:.2f} {.56 * r:.2f} {-.62 * r:.2f}",
                "failure": f"M{-.32 * r:.2f} {-.32 * r:.2f}l{.64 * r:.2f} {.64 * r:.2f}m0 {-.64 * r:.2f}l{-.64 * r:.2f} {.64 * r:.2f}",
                }.get(state, f"M{-.4 * r:.2f} 0h{.8 * r:.2f}")
        return (f'<g transform="translate({cx:g} {cy:g})"><circle r="{r:g}" fill="{color}"/><path d="{mark}" fill="none" '
                f'stroke="{self.t["card"]}" stroke-width="{r * .24:.2f}" stroke-linecap="round" stroke-linejoin="round"/></g>')

    def svg(self, title: str, desc: str) -> str:
        t = self.t
        still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
            f'role="img" aria-labelledby="t d"><title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
            f"<style>{self.css}{still}</style><defs>{''.join(self.defs)}{''.join(self.used.values())}</defs>"
            f'<rect x=".75" y=".75" width="{self.w - 1.5}" height="{self.h - 1.5}" rx="13" fill="{t["card"]}" '
            f'stroke="{t["edge"]}" stroke-width="1.5"/>{"".join(self.body)}</svg>\n'
        )
