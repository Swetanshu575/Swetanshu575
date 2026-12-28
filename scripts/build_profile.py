"""Build every SVG used on the profile README.

    python scripts/build_profile.py            # redraw from the files in data/
    python scripts/build_profile.py --fetch    # refresh those files from GitHub first

The --fetch option needs GITHUB_TOKEN. The workflow in .github/workflows/profile.yml runs it daily.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import urllib.request
from datetime import date, timedelta
from pathlib import Path

from cards import card, health, panel, picture, spoken
from pixel import Layer, document
from projects import CARDS, PANELS, TESTED

ROOT = Path(__file__).resolve().parent.parent
ASSETS, DATA, CI = ROOT / "assets", ROOT / "data" / "contributions.json", ROOT / "data" / "ci.json"
USER = "Swetanshu575"
HOME = f"https://github.com/{USER}"

INK, WALL, WALL_LINE, FLOOR = "#0c1220", "#152036", "#1a2842", "#0e1626"
PAPER, MUTED, AMBER, CORAL, MINT, SKY = "#f3ead7", "#8fa3bf", "#ffb84d", "#ff6f59", "#5fd6a8", "#6cb8ff"
WOOD, WOOD_DARK, FRAME = "#8a5a3b", "#5f3c28", "#33486b"


# --------------------------------------------------------------------------- hero
def hero() -> str:
    rng = random.Random(575)
    layers: list[Layer] = []
    static = Layer()
    static.rect(0, 0, 200, 72, WALL).rect(0, 72, 200, 8, FLOOR).rect(0, 71, 200, 1, "#22324f")
    for row, y in enumerate(range(5, 70, 6)):  # brick texture
        for x in range(-6 + (row % 2) * 7, 200, 14):
            if rng.random() < 0.45:
                static.rect(max(x, 0), y, 6, 1, WALL_LINE)

    # Window with a dusk gradient and a small skyline.
    static.rect(120, 4, 74, 34, FRAME)
    for i, color in enumerate(["#0f1b3d", "#152650", "#1f3566", "#2f4a7d", "#4d6592", "#8a7a93", "#c98a7c"]):
        static.rect(122, 6 + i * 4, 70, 4, color)
    static.rect(122, 34, 70, 2, "#e9a06b")
    static.rect(174, 9, 6, 6, "#fbf3d5").rect(173, 10, 8, 4, "#fbf3d5").rect(176, 11, 2, 2, "#ddd2ac")
    x = 122
    while x < 192:
        w, h = rng.randint(4, 8), rng.randint(5, 15)
        w = min(w, 192 - x)
        static.rect(x, 36 - h, w, h, rng.choice(["#101a33", "#142140", "#0c152b"]))
        for wy in range(37 - h, 35, 2):
            for wx in range(x + 1, x + w - 1, 2):
                if rng.random() < 0.38:
                    static.rect(wx, wy, 1, 1, AMBER)
        x += w
    layers.append(static)
    for n in range(3):  # stars twinkle in three groups
        stars = Layer("tw", f"animation-delay:-{n * 1.1:.1f}s")
        for _ in range(7):
            stars.rect(rng.randint(124, 171), rng.randint(7, 18), 1, 1, "#ffffff")
        layers.append(stars)
    layers.append(Layer("shoot").rect(0, 0, 3, 1, "#ffffff").rect(-3, -1, 3, 1, "#a9c4ee"))

    mullion = Layer().rect(156, 6, 1, 30, FRAME).rect(122, 20, 70, 1, FRAME).rect(118, 38, 78, 2, "#415a85")
    layers.append(mullion)

    # Desk, monitors and mug.
    furniture = Layer()
    furniture.rect(106, 58, 90, 3, WOOD).rect(106, 61, 90, 1, WOOD_DARK)
    furniture.rect(109, 62, 3, 11, WOOD_DARK).rect(190, 62, 3, 11, WOOD_DARK)
    for mx, mw in ((117, 26), (151, 26)):  # two monitors
        furniture.rect(mx, 41, mw, 15, "#070b14").rect(mx + 1, 42, mw - 2, 13, "#0b1424")
        furniture.rect(mx + mw // 2 - 1, 56, 3, 1, "#070b14").rect(mx + mw // 2 - 4, 57, 9, 1, "#070b14")
    furniture.rect(184, 54, 4, 4, CORAL).rect(188, 55, 1, 2, CORAL)
    layers.append(furniture)

    # Left monitor: loss curve drawn point by point.
    points = [2, 3, 3, 5, 5, 6, 7, 6, 8, 8, 9, 8, 9, 9, 10, 9, 10, 10, 10, 10, 10, 10]
    layers.append(Layer().rect(119, 53, 22, 1, "#24375a").rect(119, 43, 1, 11, "#24375a"))
    for i, depth in enumerate(points[1:], start=1):
        layers.append(Layer("plot", f"animation-delay:{i * 0.22:.2f}s").rect(119 + i, 42 + depth, 1, 1, MINT))

    # Right monitor: code scrolls behind a clip.
    code = Layer("scroll")
    for repeat in range(2):
        line_rng = random.Random(8)
        for row in range(12):
            cx, cy = 153 + line_rng.choice([0, 0, 2, 4]), 43 + row * 2 + repeat * 24
            for _ in range(line_rng.randint(1, 3)):
                width = line_rng.randint(2, 6)
                if cx + width > 175:
                    break
                code.rect(cx, cy, width, 1, line_rng.choice([SKY, CORAL, AMBER, PAPER, MINT]))
                cx += width + 1
    layers_after = ['<clipPath id="scr"><rect x="152" y="42" width="24" height="13"/></clipPath>',
                    f'<g clip-path="url(#scr)">{code.svg()}</g>']

    # Developer, seen from behind, with two typing frames.
    person = Layer("bob").sprite(137, 41, [
        "....hhhhhhhh....",
        "..hhhhhhhhhhhh..",
        ".hhhhHHhhhhhhhh.",
        ".hhhHHhhhhhhhhh.",
        "pphhhhhhhhhhhhpp",
        "pPhhhhhhhhhhhhPp",
        "pPhhhhhhhhhhhhPp",
        "pphhhhhhhhhhhhpp",
        "..shhhhhhhhhhs..",
        "...sshhhhhhss...",
        ".....ssssss.....",
        ".....ssssss.....",
    ], {"h": "#1b1410", "H": "#33261d", "p": CORAL, "P": "#b94736", "s": "#b97b56"})
    body = Layer().sprite(132, 53, [
        "......tttttttttttttt......",
        "...tttttttttttttttttttt...",
        "..tttttttttttttttttttttt..",
        ".tttttttttttttttttttttttt.",
        ".ttttTtttttttttttttttTttt.",
        ".ttttTtttttttttttttttTttt.",
        ".ttttTtttttttttttttttTttt.",
        ".ttttTtttttttttttttttTttt.",
    ], {"t": "#2f7f79", "T": "#236460"})
    chair = Layer().rect(135, 59, 20, 13, "#26334d").rect(136, 60, 18, 11, "#2f4063").rect(143, 72, 4, 4, "#1a2438")
    chair.rect(137, 76, 16, 1, "#1a2438").rect(137, 77, 2, 1, "#1a2438").rect(151, 77, 2, 1, "#1a2438")
    arm_palette = {"t": "#2f7f79", "s": "#b97b56"}
    arms_a = Layer("fa").sprite(130, 54, ["..tt", ".ttt", "sstt"], arm_palette).sprite(156, 55, ["tt..", "ttss"], arm_palette)
    arms_b = Layer("fb").sprite(130, 55, ["..tt", "sstt"], arm_palette).sprite(156, 54, ["tt..", "ttt.", "ttss"], arm_palette)

    cat = Layer().sprite(177, 29, [
        ".c...c...",
        ".cc.cc...",
        ".ccccc...",
        ".cgcgc...",
        ".ccccccc.",
        "..ccccccc",
        "..ccccccc",
        "..ccccccc",
        "..cc.cccc",
    ], {"c": "#0a0f1c", "g": AMBER})
    tail_a = Layer("fa slow").sprite(186, 32, [".c", ".c", "c.", "c."], {"c": "#0a0f1c"})
    tail_b = Layer("fb slow").sprite(186, 33, ["cc", "c.", "c."], {"c": "#0a0f1c"})
    steam = [Layer("steam", f"animation-delay:-{d}s").rect(185 + o, 51, 1, 2, "#b9c8de") for o, d in ((0, 0), (2, 1.2))]

    # Name with an offset shadow, then a prompt that types four lines in turn.
    name = Layer()
    for dx, dy, color in ((1, 1, INK), (0, 0, PAPER)):
        name.text(6 + dx, 12 + dy, "SWETANSHU", color, 2)
    for dx, dy, color in ((1, 1, INK), (0, 0, AMBER)):
        name.text(6 + dx, 29 + dy, "PRASAD", color, 2)
    name.text(6, 49, "AI/ML DEVELOPER", MUTED)
    name.text(6, 61, ">", MINT)

    typed = ""
    lines = ["AI AGENTS", "COMPUTER VISION", "RAG SYSTEMS", "PYTHON BACKENDS"]
    for n, line in enumerate(lines):
        text = Layer().text(16, 61, line, PAPER)
        cover = (f'<g class="cover" style="animation-delay:{n * 4}s"><rect x="16" y="60" width="92" height="9" fill="{WALL}"/>'
                 f'<rect x="16" y="61" width="5" height="7" fill="{MINT}"/></g>')
        first = " first" if n == 0 else ""
        typed += (f'<g class="line{first}" style="animation-delay:{n * 4}s"><g clip-path="url(#prompt)">{text.svg()}{cover}</g></g>')

    css = (
        ".tw{animation:tw 3.3s steps(2) infinite}@keyframes tw{50%{opacity:.15}}"
        ".shoot{animation:sh 9s linear infinite;opacity:0}"
        "@keyframes sh{0%,70%{transform:translate(127px,8px);opacity:0}71%{opacity:1}76%{transform:translate(152px,16px);opacity:0}100%{opacity:0}}"
        ".plot{animation:pl 7s steps(1) infinite both}@keyframes pl{0%{opacity:0}1%,90%{opacity:1}91%,100%{opacity:0}}"
        ".scroll{animation:sc 9.6s steps(24) infinite}@keyframes sc{to{transform:translateY(-24px)}}"
        ".bob{animation:bob 1.6s steps(1) infinite}@keyframes bob{50%{transform:translateY(1px)}}"
        ".fa{animation:fa .5s steps(1) infinite}.fb{opacity:0;animation:fb .5s steps(1) infinite}"
        "@keyframes fa{50%{opacity:0}}@keyframes fb{50%{opacity:1}}.slow{animation-duration:2.4s}"
        ".steam{animation:st 2.4s steps(6) infinite}@keyframes st{0%{opacity:.8}to{transform:translateY(-6px);opacity:0}}"
        ".line{opacity:0;animation:ln 16s steps(1) infinite}.first{opacity:1}@keyframes ln{0%{opacity:1}25%,100%{opacity:0}}"
        ".cover{transform:translateX(92px);animation:cv 16s infinite both}"
        "@keyframes cv{0%{transform:translateX(0);animation-timing-function:steps(15)}10%,100%{transform:translateX(90px)}}"
    )
    parts = [layer.svg() for layer in layers] + layers_after
    parts += [layer.svg() for layer in (cat, tail_a, tail_b, *steam, body, arms_a, arms_b, person, chair, name)]
    parts.append('<clipPath id="prompt"><rect x="16" y="60" width="90" height="9"/></clipPath>' + typed)
    return document(200, 80, 6, "Swetanshu Prasad, AI/ML developer",
                    "Pixel-art animation of a developer typing at two monitors beside a window at dusk, with a cat on the sill.",
                    css, "".join(parts))


# ------------------------------------------------------------------- contribution city
def weekly(counts: list[int]) -> list[int]:
    return [sum(counts[i:i + 7]) for i in range(0, len(counts), 7)][-53:]


def city(data: dict) -> str:
    """One building per week of the last year. Height and lit windows follow that week's contributions."""
    counts, start = data["counts"], date.fromisoformat(data["start"])
    weeks, total = weekly(counts), sum(counts)
    rng = random.Random(7)
    width, ground = 53 * 5 + 11, 62
    base = Layer()
    for i, color in enumerate(["#0c1220", "#0f182b", "#132038", "#182947", "#213558", "#2f4468"]):
        base.rect(0, i * 11, width, 11, color)
    base.rect(0, ground, width, 14, "#0a101c").rect(0, ground, width, 1, "#33486b")
    for x in range(3, width, 8):
        base.rect(x, ground + 3, 4, 1, "#33486b")
    layers = [base]
    for n in range(3):
        stars = Layer("tw", f"animation-delay:-{n}s")
        for _ in range(16):
            stars.rect(rng.randint(2, width - 3), rng.randint(12, 34), 1, 1, "#dfe9ff")
        layers.append(stars)

    peak = max(weeks) or 1
    buildings, lit = Layer(), [Layer("bl", f"animation-delay:-{d}s") for d in (0, 1.7, 3.1)]
    for i, value in enumerate(weeks):
        x = 6 + i * 5
        height = 2 if value == 0 else 6 + round(32 * value / peak)
        buildings.rect(x, ground - height, 4, height, "#26395c" if value == 0 else ["#35507c", "#3d5b8c"][i % 2])
        if value:
            buildings.rect(x, ground - height, 4, 1, "#5f82b8")
            slots = [(x + dx, y) for y in range(ground - height + 2, ground - 1, 2) for dx in (1, 2)]
            for slot in slots:
                rng.choice(lit).rect(*slot, 1, 1, AMBER)
            if value == peak:
                buildings.rect(x + 1, ground - height - 4, 1, 4, "#5f82b8")
                layers.append(Layer("tw").rect(x + 1, ground - height - 5, 1, 1, CORAL))
    layers += [buildings, *lit]

    months = Layer()
    for offset in range(len(counts)):
        day = start + timedelta(days=offset)
        x = 6 + offset * 5 // 7 - 8
        if day.day == 15 and x >= 2 and x + 17 < width:
            months.text(x, ground + 6, day.strftime("%b"), MUTED)
    label = "1 PUBLIC CONTRIBUTION" if total == 1 else f"{total} PUBLIC CONTRIBUTIONS"
    months.text(6, 3, f"{label} IN THE LAST YEAR", PAPER)
    layers.append(months)

    car = Layer("car").rect(0, ground + 1, 5, 1, CORAL).rect(1, ground, 3, 1, CORAL).rect(5, ground + 1, 1, 1, "#fff3c4")
    layers.append(car)
    css = (".tw{animation:tw 3s steps(2) infinite}@keyframes tw{50%{opacity:.15}}"
           ".bl{animation:bl 5s steps(1) infinite}@keyframes bl{80%{opacity:.35}88%{opacity:1}}"
           f".car{{animation:car 16s linear infinite}}@keyframes car{{from{{transform:translateX(-8px)}}to{{transform:translateX({width}px)}}}}")
    return document(width, 76, 4, f"{total} public contributions in the last year, drawn as a city",
                    "Each building is one week. Taller buildings with more lit windows had more contributions.",
                    css, "".join(layer.svg() for layer in layers))


# ------------------------------------------------------------------------ skills
SKILLS = [
    ("LANGUAGES", AMBER, ["PYTHON", "SQL", "C", "C++", "JAVA", "TYPESCRIPT"]),
    ("MACHINE LEARNING", MINT, ["PYTORCH", "TRANSFORMERS", "SCIKIT-LEARN", "XGBOOST", "LORA / PEFT", "SEGFORMER"]),
    ("LLMS + AGENTS", SKY, ["LANGCHAIN", "LANGGRAPH", "RAG", "FAISS", "CHROMADB", "OLLAMA"]),
    ("SHIPPING", CORAL, ["FASTAPI", "STREAMLIT", "DOCKER", "GITHUB ACTIONS", "LINUX", "GIT"]),
]


def skills() -> str:
    width, panel_w, panel_h = 300, 142, 70
    base = Layer().rect(0, 0, width, 2 * panel_h + 18, WALL)
    glow: list[Layer] = []
    for n, (title, color, items) in enumerate(SKILLS):
        px, py = 6 + (n % 2) * (panel_w + 4), 6 + (n // 2) * (panel_h + 6)
        base.rect(px, py, panel_w, panel_h, "#0e1728").rect(px, py, panel_w, 11, "#1f2f4d")
        base.rect(px + 4, py + 3, 5, 5, color).text(px + 13, py + 2, title, PAPER)
        glow.append(Layer("tw", f"animation-delay:-{n * 0.8}s").rect(px + panel_w - 7, py + 4, 3, 3, color))
        for i, item in enumerate(items):
            ix, iy = px + 5, py + 15 + i * 9
            base.rect(ix, iy + 2, 2, 2, color).text(ix + 6, iy, item, "#c9d5e8")
    css = ".tw{animation:tw 2.4s steps(2) infinite}@keyframes tw{50%{opacity:.2}}"
    listing = "; ".join(f"{t.title()}: {', '.join(i.title() for i in items)}" for t, _, items in SKILLS)
    return document(width, 2 * panel_h + 18, 4, "Skills", listing, css, "".join(x.svg() for x in [base, *glow]))


# ------------------------------------------------------------------------- data
def fetch() -> dict:
    query = "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": USER},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    return {"start": days[0]["date"], "counts": [day["contributionCount"] for day in days]}


def get(url: str) -> bytes:
    headers = {"User-Agent": USER}
    if url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as response:
        return response.read()


def warn(message: str) -> None:
    print(f"::warning::{message}")


def fetch_ci(known: dict) -> dict:
    """Latest finished test run of each repository. A repository that cannot be read keeps its last known run."""
    result, read = {}, 0
    for repo in TESTED:
        try:
            url = f"https://api.github.com/repos/{USER}/{repo}/actions/workflows/ci.yml/runs?event=push&status=completed&per_page=1"
            runs = json.loads(get(url))["workflow_runs"]
            read += 1
            if runs:
                result[repo] = {"conclusion": runs[0]["conclusion"], "finished": runs[0]["updated_at"]}
        except (OSError, KeyError, ValueError) as error:
            warn(f"Could not read the tests of {repo}: {error}")
            if repo in known:
                result[repo] = known[repo]
    checked = date.today().isoformat() if read else known.get("checked")
    return {**result, "checked": checked} if checked else result


def check_numbers() -> None:
    """Warn when a number shown on the profile is no longer in its project's own files."""
    for p in PANELS:
        name = p.get("proof_file", "README.md")
        try:
            source = get(f"https://raw.githubusercontent.com/{USER}/{p['repo']}/HEAD/{name}").decode()
        except (OSError, ValueError) as error:
            warn(f"Could not check the numbers of {p['title']}: {error}")
            continue
        missing = [text for text in p["proof"] if text not in source]
        if missing:
            warn(f"{p['title']}: {name} no longer contains {missing}. Update scripts/projects.py")
        else:
            print(f"{p['title']}: numbers match {name}")


def write_readme() -> None:
    """Refresh the two picture grids in README.md, between their marker comments."""
    readme = ROOT / "README.md"
    text = readme.read_text()
    grids = {
        "projects": [picture(f"{HOME}/{p['repo']}", f"cards/{p['slug']}", f"{p['name']}: {' '.join(p['text'])}. Built with {p['stack']}")
                     for p in CARDS],
        "performance": [picture(f"{HOME}/{p['repo']}{p['link']}", f"metrics/{p['slug']}", f"{p['title']}: {spoken(p)}") for p in PANELS]
        + [picture(f"{HOME}?tab=repositories&type=source", "metrics/tests", "Latest test run of each of my repositories")],
    }
    for name, images in grids.items():
        start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
        head, rest = text.split(start)
        text = head + start + '\n<p align="center">\n' + "\n".join(images) + "\n</p>\n" + end + rest.split(end)[1]
    readme.write_text(text)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="refresh the data from GitHub")
    ci = json.loads(CI.read_text()) if CI.exists() else {}
    if parser.parse_args().fetch:
        try:
            DATA.write_text(json.dumps(fetch()) + "\n")
        except (OSError, KeyError, TypeError, ValueError) as error:  # keep the last good data
            warn(f"Could not refresh contributions: {error}")
        ci = fetch_ci(ci)
        CI.write_text(json.dumps(ci, indent=1) + "\n")
        check_numbers()
    data = json.loads(DATA.read_text())
    art = {"hero": hero(), "city": city(data), "skills": skills()}
    for theme in ("dark", "light"):
        art |= {f"cards/{p['slug']}-{theme}": card(p, ci, theme) for p in CARDS}
        art |= {f"metrics/{p['slug']}-{theme}": panel(p, theme) for p in PANELS}
        art[f"metrics/tests-{theme}"] = health(TESTED, ci, theme)
    for name, svg in art.items():
        path = ASSETS / f"{name}.svg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(svg)
        print(f"{path.relative_to(ROOT)}  {len(svg) / 1024:.0f} KB")
    write_readme()


if __name__ == "__main__":
    main()
