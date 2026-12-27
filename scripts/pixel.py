"""A tiny pixel-art engine that writes animated SVG.

Everything is drawn on a coarse grid with rect() calls. Pixels of one colour are
merged into a single path, so a full scene stays small enough for a README.
Animations are plain CSS, which GitHub allows inside an <img> SVG.
"""

from __future__ import annotations

from collections import defaultdict
from html import escape

# Classic 5x7 bitmap font: five columns per glyph, bit 0 is the top row.
FONT = {
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941",
    "F": "7F09090901", "G": "3E4149497A", "H": "7F0808087F", "I": "00417F4100", "J": "2040413F01",
    "K": "7F08142241", "L": "7F40404040", "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E",
    "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946", "S": "4649494931", "T": "01017F0101",
    "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463", "Y": "0708700807",
    "Z": "6151494543", "0": "3E5149453E", "1": "00427F4000", "2": "4261514946", "3": "2141454B31",
    "4": "1814127F10", "5": "2745454539", "6": "3C4A494930", "7": "0171090503", "8": "3649494936",
    "9": "064949291E", ".": "0060600000", ",": "0050300000", ":": "0036360000", "-": "0808080808",
    "/": "2010080402", "+": "08083E0808", "&": "3649552250", ">": "0041221408", "(": "001C224100",
    ")": "0041221C00", "_": "4040404040", "%": "2313086462", "#": "147F147F14", " ": "0000000000",
}


class Layer:
    """One group of pixels, optionally animated through a CSS class or style."""

    def __init__(self, cls: str = "", style: str = "") -> None:
        self.cls, self.style = cls, style
        self.px: dict[tuple[int, int], str] = {}

    def rect(self, x: int, y: int, w: int, h: int, color: str) -> Layer:
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px[(i, j)] = color
        return self

    def sprite(self, x: int, y: int, rows: list[str], palette: dict[str, str]) -> Layer:
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in palette:
                    self.px[(x + i, y + j)] = palette[ch]
        return self

    def text(self, x: int, y: int, value: str, color: str, scale: int = 1) -> Layer:
        for n, ch in enumerate(value.upper()):
            glyph = bytes.fromhex(FONT[ch])
            for col, bits in enumerate(glyph):
                for row in range(7):
                    if bits >> row & 1:
                        self.rect(x + (n * 6 + col) * scale, y + row * scale, scale, scale, color)
        return self

    def svg(self) -> str:
        rows: dict[int, dict[int, str]] = defaultdict(dict)
        for (x, y), color in self.px.items():
            rows[y][x] = color
        # Horizontal runs first, then stack identical runs vertically.
        open_runs: dict[tuple[int, int, str], list[int]] = {}
        done: dict[str, list[str]] = defaultdict(list)

        def close(key: tuple[int, int, str], span: list[int]) -> None:
            x, w, color = key
            done[color].append(f"M{x} {span[0]}h{w}v{span[1]}h-{w}z")

        for y in range(min(rows, default=0), max(rows, default=-1) + 2):
            runs, line = set(), rows.get(y, {})
            xs = sorted(line)
            i = 0
            while i < len(xs):
                start, color = xs[i], line[xs[i]]
                while i + 1 < len(xs) and xs[i + 1] == xs[i] + 1 and line[xs[i + 1]] == color:
                    i += 1
                runs.add((start, xs[i] - start + 1, color))
                i += 1
            for key in [k for k in open_runs if k not in runs]:
                close(key, open_runs.pop(key))
            for key in sorted(runs):
                if key in open_runs:
                    open_runs[key][1] += 1
                else:
                    open_runs[key] = [y, 1]
        paths = "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in done.items())
        attrs = (f' class="{self.cls}"' if self.cls else "") + (f' style="{self.style}"' if self.style else "")
        return f"<g{attrs}>{paths}</g>"


def document(w: int, h: int, scale: int, title: str, desc: str, css: str, body: str, radius: int = 2) -> str:
    """Wrap layers in a standalone SVG with an accessible title and reduced-motion support."""
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * scale}" height="{h * scale}" '
        f'shape-rendering="crispEdges" role="img" aria-labelledby="t d">'
        f'<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>'
        f"<style>{css}{still}</style>"
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{radius}"/></clipPath>'
        f'<g clip-path="url(#card)">{body}</g></svg>\n'
    )
