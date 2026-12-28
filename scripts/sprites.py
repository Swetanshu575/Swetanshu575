"""One small pixel scene for each project card, on a 16 by 16 grid."""

from __future__ import annotations

from pixel import Layer

NIGHT, DEEP, WALL = "#152036", "#0c1220", "#1f2f4d"
PAPER, MUTED, AMBER, CORAL, MINT, SKY = "#f3ead7", "#8fa3bf", "#ffb84d", "#ff6f59", "#5fd6a8", "#6cb8ff"

CSS = (
    ".a{animation:a 1.6s steps(1) infinite}.b{opacity:0;animation:b 1.6s steps(1) infinite}"
    "@keyframes a{50%{opacity:0}}@keyframes b{50%{opacity:1}}"
    ".hop{animation:hop 1.6s steps(1) infinite}@keyframes hop{50%{transform:translateY(-1px)}}"
    ".wink{opacity:0;animation:wink 4s steps(1) infinite}@keyframes wink{90%{opacity:1}96%{opacity:0}}"
    ".beam{animation:beam 3.2s steps(12) infinite alternate}@keyframes beam{to{transform:translateY(12px)}}"
    ".drop{animation:drop 3.2s steps(6) infinite}@keyframes drop{0%{transform:translateY(-6px)}45%,90%{transform:none;opacity:1}91%,100%{opacity:0}}"
)


def vault() -> list[Layer]:
    box = Layer().rect(2, 6, 12, 9, "#5b6f92").rect(3, 7, 10, 7, "#33486b").rect(3, 15, 2, 1, DEEP).rect(11, 15, 2, 1, DEEP)
    box.rect(6, 9, 4, 3, AMBER).rect(7, 8, 2, 5, AMBER).rect(7, 10, 2, 1, "#8a5a3b").rect(12, 9, 1, 3, MUTED)
    paper = Layer("drop").rect(5, 1, 6, 5, PAPER).rect(6, 2, 4, 1, MUTED).rect(6, 4, 3, 1, CORAL)
    return [paper, box]


def shield() -> list[Layer]:
    base = Layer().sprite(2, 1, [
        "ssssssssssss", "sSSSSSSSSSSs", "sSSSSSSSSSSs", "sSSSSSSSSSSs", "sSSSSSSSSSSs", "sSSSSSSSSSSs", "sSSSSSSSSSSs",
        "sSSSSSSSSSSs", ".sSSSSSSSSs.", ".sSSSSSSSSs.", "..sSSSSSSs..", "...sSSSSs...", "....sSSs....", ".....ss.....",
    ], {"s": SKY, "S": "#24508a"})
    check = Layer("a").sprite(4, 4, ["......pp", ".....ppp", "pp..ppp.", "ppppp...", ".ppp....", "..p....."], {"p": PAPER})
    glow = Layer("b").sprite(4, 4, ["......pp", ".....ppp", "pp..ppp.", "ppppp...", ".ppp....", "..p....."], {"p": MINT})
    return [base, check, glow]


def temple() -> list[Layer]:
    tower = Layer().rect(0, 15, 16, 1, "#5f3c28")
    for i, (x, w, color) in enumerate([(6, 4, AMBER), (5, 6, "#c98a7c"), (4, 8, AMBER), (3, 10, "#c98a7c")]):
        tower.rect(x, 7 + i * 2, w, 2, color)
        for dx in range(x + 1, x + w - 1, 2):
            tower.rect(dx, 8 + i * 2, 1, 1, "#5f3c28")
    tower.rect(7, 13, 2, 2, "#3a2418")
    pin = Layer("hop").sprite(5, 1, [".cccc.", "ccppcc", "ccppcc", ".cccc.", "..cc.."], {"c": CORAL, "p": PAPER})
    return [tower, pin]


def owl() -> list[Layer]:
    sky = Layer().rect(12, 2, 3, 3, "#fbf3d5").rect(12, 2, 1, 1, NIGHT).rect(13, 3, 1, 1, "#ddd2ac").rect(14, 8, 1, 1, PAPER).rect(6, 1, 1, 1, MUTED).rect(12, 11, 1, 1, MUTED)
    bird = Layer().sprite(1, 3, [
        "b........b", "bb.bbbb.bb", "bbbbbbbbbb", "byyybbyyyb", "bykybbykyb", "byyyooyyyb", "bbbboobbbb",
        "bblllllLbb", "bblLlLlbbb", "bbllllllbb", ".bbbbbbbb.", "..oo..oo..",
    ], {"b": "#8a5a3b", "y": "#fff3c4", "k": DEEP, "o": AMBER, "l": "#c79a6b", "L": "#a87848"})
    branch = Layer().rect(0, 14, 16, 1, "#5f3c28").rect(13, 13, 2, 1, MINT)
    lids = Layer("wink").rect(2, 6, 3, 3, "#6d452c").rect(6, 6, 3, 3, "#6d452c")
    return [sky, bird, branch, lids]


def heart() -> list[Layer]:
    shape = [".ccc...ccc..", "cPcccccccccc", "cccccccccccc", "cccccccccccc", "cccccccccccc", ".cccccccccc.",
             "..cccccccc..", "...cccccc...", "....cccc....", ".....cc....."]
    palette = {"c": CORAL, "P": "#ffc3b5"}
    line = Layer().sprite(1, 5, ["......p.......", ".....ppp......", "ppppp..p.ppppp", ".......pp....."], {"p": PAPER})
    return [Layer("hop").sprite(2, 3, shape, palette), line]


def wall() -> list[Layer]:
    board = Layer().rect(1, 1, 14, 14, "#c9c2b4").rect(8, 1, 1, 14, "#a59d8d")
    crack = Layer().sprite(2, 2, ["k....", ".k...", ".kk..", "..k..", "..kk.", "...k.", "..k..", "..k..", ".k..."], {"k": "#4a4438"})
    box = Layer("a").rect(10, 4, 4, 1, MINT).rect(10, 9, 4, 1, MINT).rect(10, 4, 1, 6, MINT).rect(13, 4, 1, 6, MINT)
    return [board, crack, box, Layer("beam").rect(1, 1, 14, 1, AMBER)]


def mic() -> list[Layer]:
    body = Layer().rect(6, 2, 4, 7, MUTED).rect(6, 3, 1, 5, PAPER).rect(7, 3, 3, 1, "#5b6f92").rect(7, 5, 3, 1, "#5b6f92")
    body.rect(4, 7, 1, 3, MINT).rect(11, 7, 1, 3, MINT).rect(5, 10, 6, 1, MINT).rect(7, 11, 2, 3, MINT).rect(5, 14, 6, 1, MINT)
    one = Layer("a").rect(2, 5, 1, 3, AMBER).rect(13, 4, 1, 5, AMBER)
    two = Layer("b").rect(2, 3, 1, 7, AMBER).rect(13, 5, 1, 3, AMBER).rect(0, 5, 1, 3, AMBER).rect(15, 5, 1, 3, AMBER)
    return [body, one, two]


def ribbon() -> list[Layer]:
    art = Layer("hop").sprite(3, 2, [
        "...pppp...", "..pp..pp..", "..p....p..", "..pp..pP..", "...pp.PP..", "...ppPP...", "....PPp...",
        "...PPppp..", "..PPp.pp..", "..PP..ppp.", ".PPP...pp.", ".PP....ppp",
    ], {"p": "#ff9ec4", "P": "#e2719f"})
    return [art, Layer("a").rect(2, 3, 1, 1, PAPER).rect(13, 6, 1, 1, PAPER), Layer("b").rect(13, 2, 1, 1, PAPER).rect(1, 9, 1, 1, PAPER)]


ART = {f.__name__: f for f in (vault, shield, temple, owl, heart, wall, mic, ribbon)}
