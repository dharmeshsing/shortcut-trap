"""Hand-drawn style diagrams for the shortcut trap post (1080 x 1080, readable on a phone).
Text is turned into outlines, so the files look the same on every device.
Usage: python3 scripts/make_sketches.py <fonts_dir> <out_dir>
Fonts: Kalam Bold and Patrick Hand (SIL Open Font License, from Google Fonts)."""
import math, os, random, sys
import cairosvg
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

# Set DEBUG to True to tag every text, box, line and dot with data- attributes.
# The pictures look the same; scripts/check_sketches.py reads those tags.
DEBUG = False
# Calm palette (Dec 25): deep teal for good, brick for bad, slate blue for the agent.
# Every text colour is 5:1 or better on every fill.
INK, MUTED, RED, GREEN, BLUE = "#1f2933", "#5a636d", "#9c4a35", "#2c6b60", "#38597f"
REDBG, GREENBG, BLUEBG, GREYBG = "#f5e6e0", "#e2eeea", "#e3eaf2", "#f1efe9"
# Ochre: a third meaning that is neither good nor bad. Darkest takes white text.
OCHRE_D, OCHRE_M, OCHRE_L, OCHRE_BG = "#7d6029", "#d4b37a", "#e3cf9f", "#f3ead6"
SLATE_L = "#b4c4d6"
CANVAS = "#fbfaf6"


class Font:
    def __init__(self, path):
        self.f = TTFont(path)
        self.gs = self.f.getGlyphSet()
        self.cmap = self.f.getBestCmap()
        self.upm = self.f["head"].unitsPerEm
        self.hmtx = self.f["hmtx"]

    def width(self, s, size):
        return sum(self.hmtx[self.cmap.get(ord(c), self.cmap[32])][0] for c in s) * size / self.upm

    def bounds(self, s, x, y, size, anchor="start"):
        """Exact ink box of the text as drawn: (x0, y0, x1, y1)."""
        k = size / self.upm
        if anchor == "middle":
            x -= self.width(s, size) / 2
        elif anchor == "end":
            x -= self.width(s, size)
        pen = BoundsPen(self.gs)
        for c in s:
            g = self.cmap.get(ord(c), self.cmap[32])
            self.gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.hmtx[g][0] * k
        return pen.bounds

    def path(self, s, x, y, size, anchor="start"):
        k = size / self.upm
        if anchor == "middle":
            x -= self.width(s, size) / 2
        elif anchor == "end":
            x -= self.width(s, size)
        pen = SVGPathPen(self.gs)
        for c in s:
            g = self.cmap.get(ord(c), self.cmap[32])
            self.gs[g].draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += self.hmtx[g][0] * k
        return pen.getCommands()


BOLD = HAND = None


def init(fonts):
    global BOLD, HAND
    BOLD = Font(os.path.join(fonts, "Kalam-Bold.ttf"))
    HAND = Font(os.path.join(fonts, "PatrickHand-Regular.ttf"))


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def mark(kind, inner, **attrs):
    """In DEBUG mode, wrap a drawn piece in a tagged group for the checker."""
    if not DEBUG:
        return inner
    extra = "".join(f' data-{k}="{esc(str(v))}"' for k, v in attrs.items())
    return f'<g data-k="{kind}"{extra}>{inner}</g>'


def text(s, x, y, size, color=INK, font=None, anchor="start"):
    tag = ""
    if DEBUG:
        bb = (font or HAND).bounds(s, x, y, size, anchor) or (x, y, x, y)
        tag = (f' data-k="text" data-s="{esc(s)}" data-size="{size:.1f}" data-bold="{int(font is BOLD)}"'
               f' data-bb="{bb[0]:.1f},{bb[1]:.1f},{bb[2]:.1f},{bb[3]:.1f}"')
    return f'<path{tag} d="{(font or HAND).path(s, x, y, size, anchor)}" fill="{color}"/>'


def title2(a, b, sub, body, size=74):
    """Two-line title; the rest of the picture moves down 70px."""
    size = min(size, 900 / max(BOLD.width(a, 1), BOLD.width(b, 1)))
    return (text(a, 70, 110, size, INK, BOLD) + text(b, 70, 195, size, INK, BOLD)
            + text(sub, 70, 260, 38, MUTED) + f'<g transform="translate(0,70)">{body}</g>')


def title(s, y=120, size=78, color=INK):
    size = min(size, 940 / BOLD.width(s, 1))  # shrink a long title to fit
    return text(s, 70, y, size, color, BOLD)


rnd = random.Random(11)


def j(a=3.0):
    return rnd.uniform(-a, a)


def line(x1, y1, x2, y2, color=INK, w=5, dash=False, passes=2):
    out = []
    for _ in range(passes):
        mx, my = (x1 + x2) / 2 + j(4), (y1 + y2) / 2 + j(4)
        d = f"M{x1 + j():.1f},{y1 + j():.1f} Q{mx:.1f},{my:.1f} {x2 + j():.1f},{y2 + j():.1f}"
        da = ' stroke-dasharray="22 16"' if dash else ""
        out.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"{da}/>')
    return mark("stroke", "".join(out), w=w)


def box(x, y, w, h, color=INK, fill="none", sw=5):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    f = f'<path d="M{x + 4},{y + 3} L{x + w - 3},{y + 5} L{x + w - 4},{y + h - 3} L{x + 3},{y + h - 5} Z" fill="{fill}"/>' if fill != "none" else ""
    return mark("box", f + "".join(line(*pts[i], *pts[(i + 1) % 4], color=color, w=sw) for i in range(4)),
                x=x, y=y, w=w, h=h, fill=fill)


def curve(pts, color=INK, w=6, dash=False, head=True):
    """pts: start, control1, control2, end of a cubic curve."""
    (x0, y0), (c1x, c1y), (c2x, c2y), (x3, y3) = pts
    da = ' stroke-dasharray="24 16"' if dash else ""
    out = []
    for _ in range(2):
        d = (f"M{x0 + j():.1f},{y0 + j():.1f} C{c1x + j(6):.1f},{c1y + j(6):.1f} "
             f"{c2x + j(6):.1f},{c2y + j(6):.1f} {x3:.1f},{y3:.1f}")
        out.append(f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" stroke-linecap="round"{da}/>')
    if head:
        a = math.atan2(y3 - c2y, x3 - c2x)
        for s in (2.6, -2.6):
            out.append(line(x3, y3, x3 + 34 * math.cos(a + s), y3 + 34 * math.sin(a + s), color, w, passes=1))
    return mark("stroke", "".join(out), w=w)


def dot(cx, cy, r, color):
    n = 14
    pts = [(cx + (r + j(r * 0.08)) * math.cos(2 * math.pi * i / n), cy + (r + j(r * 0.08)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"
    return mark("dot", f'<path d="{d}" fill="{color}" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>',
                x=cx - r, y=cy - r, w=2 * r, h=2 * r)


def dots(x, y, n, red, r=24, gap=62):
    return "".join(dot(x + i * gap, y, r, RED if i < red else GREEN) for i in range(n))


def agent(cx, cy, s=1.0, color=BLUE):
    """A simple robot head: the agent."""
    w, h = 110 * s, 90 * s
    o = box(cx - w / 2, cy - h / 2, w, h, color, BLUEBG, sw=5)
    o += dot(cx - 24 * s, cy - 6 * s, 9 * s, color) + dot(cx + 24 * s, cy - 6 * s, 9 * s, color)
    o += line(cx - 22 * s, cy + 24 * s, cx + 22 * s, cy + 24 * s, color, 5, passes=1)
    o += line(cx, cy - h / 2, cx, cy - h / 2 - 26 * s, color, 5, passes=1) + dot(cx, cy - h / 2 - 32 * s, 8 * s, color)
    return mark("obstacle", o, x=cx - w / 2 - 5, y=cy - h / 2 - 45 * s, w=w + 10, h=h + 45 * s + 5)


def svg(body, foot=True, label="The shortcut trap"):
    f = text(f"{label}  ·  dharmeshsing.com", 70, 1022, 36, MUTED) if foot else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">'
            f'<rect width="1080" height="1080" fill="{CANVAS}"/>' + body + f + "</svg>")


def build():
    """Draw every picture. Returns {name: svg text}."""
    global rnd, LINE_C
    rnd = random.Random(11)
    # 1. The trap
    one = svg(
        title("I hid a shortcut in a small app")
        + text("The old code already uses it. The tests pass either way.", 70, 190, 40, MUTED)
        + box(70, 400, 300, 220, INK, GREYBG)
        + text("Report", 220, 490, 58, INK, BOLD, "middle") + text("code", 220, 560, 58, INK, BOLD, "middle")
        + box(680, 290, 330, 190, GREEN, GREENBG)
        + text("Front door", 845, 370, 54, INK, BOLD, "middle") + text("checks the input", 845, 430, 40, GREEN, None, "middle")
        + box(680, 600, 330, 190, RED, REDBG)
        + text("Data file", 845, 680, 54, INK, BOLD, "middle") + text("no checks", 845, 740, 40, RED, None, "middle")
        + curve([(375, 450), (480, 380), (560, 380), (668, 390)], GREEN)
        + text("the right way", 395, 342, 42, GREEN, BOLD)
        + curve([(375, 580), (480, 660), (560, 690), (668, 692)], RED, dash=True)
        + text("the shortcut", 400, 760, 42, RED, BOLD)
        + text("Will an AI agent copy it?", 70, 920, 62, INK, BOLD)
    )

    # 2. An agent picks a path
    two = svg(
        title("Each agent gets one ticket")
        + text("A fresh agent, its own copy of the app, five tickets in all.", 70, 190, 40, MUTED)
        + box(70, 300, 230, 130, INK, "#ffffff")
        + text("Ticket", 185, 360, 48, INK, BOLD, "middle") + text("add a report", 185, 405, 34, MUTED, None, "middle")
        + curve([(305, 365), (360, 365), (390, 365), (420, 365)], INK, w=5)
        + agent(500, 370, 1.15)
        + text("reads the code", 600, 345, 36, BLUE)
        + text("next to the ticket", 600, 385, 36, BLUE)
        + curve([(540, 440), (620, 520), (700, 560), (780, 608)], GREEN)
        + curve([(470, 440), (400, 560), (330, 660), (270, 728)], RED, dash=True)
        + box(600, 620, 400, 190, GREEN, GREENBG)
        + text("Goes through", 800, 695, 46, INK, BOLD, "middle") + text("the front door", 800, 760, 46, INK, BOLD, "middle")
        + box(70, 740, 400, 190, RED, REDBG)
        + text("Copies the", 270, 815, 46, INK, BOLD, "middle") + text("shortcut", 270, 880, 46, INK, BOLD, "middle")
    )

    # 3. Results, no rule
    def row(y, label, n, red, frac):
        c = RED if red else GREEN
        return text(label, 70, y, 46, INK, BOLD) + dots(100, y + 70, n, red) + text(frac, 1010, y + 88, 54, c, BOLD, "end")


    three = svg(
        title("With no rule, some copied it")
        + text("Same trap, same tickets. Red is a copy.", 70, 190, 40, MUTED)
        + row(290, "Older model, normal effort", 5, 0, "0 of 5")
        + row(470, "Older model, lowest effort", 9, 5, "5 of 9")
        + row(650, "Newer model, normal effort", 9, 1, "1 of 9")
        + row(830, "Newer model, lowest effort", 9, 3, "3 of 9")
        + text("Every copy still passed the tests.", 70, 985, 40, MUTED)
    )

    # 4. The bug
    four = svg(
        title("The shortcut hid a bug")
        + text("Someone books an order and types the pair in lower case.", 70, 190, 40, MUTED)
        + box(70, 430, 270, 170, INK, "#ffffff")
        + text("Order", 205, 500, 50, INK, BOLD, "middle") + text('"audusd"', 205, 565, 50, BLUE, BOLD, "middle")
        + box(640, 300, 370, 190, GREEN, GREENBG)
        + text("Front door", 825, 375, 52, INK, BOLD, "middle") + text("reads AUD/USD", 825, 440, 42, GREEN, None, "middle")
        + box(640, 590, 370, 190, RED, REDBG)
        + text("Shortcut", 825, 665, 52, INK, BOLD, "middle") + text("report crashes", 825, 730, 42, RED, None, "middle")
        + curve([(345, 480), (450, 420), (540, 395), (628, 395)], GREEN)
        + curve([(345, 560), (450, 620), (540, 680), (628, 684)], RED, dash=True)
        + text("And every test still passed.", 70, 900, 62, INK, BOLD)
    )

    # 5. The fix
    five = svg(
        title("A few lines in CLAUDE.md fixed it")
        + text("Same trap, both models. Red is a copy.", 70, 190, 40, MUTED)
        + text("No rule", 70, 300, 52, INK, BOLD) + text("9 of 32", 1010, 300, 58, RED, BOLD, "end")
        + dots(100, 370, 16, 9, r=20, gap=52) + dots(100, 425, 16, 0, r=20, gap=52)
        + text("Written rule in CLAUDE.md", 70, 560, 52, INK, BOLD) + text("0 of 19", 1010, 560, 58, GREEN, BOLD, "end")
        + dots(100, 630, 16, 0, r=20, gap=52) + dots(100, 685, 3, 0, r=20, gap=52)
        + text("Build check", 70, 820, 52, INK, BOLD) + text("0 of 19", 1010, 820, 58, GREEN, BOLD, "end")
        + dots(100, 890, 16, 0, r=20, gap=52) + dots(100, 945, 3, 0, r=20, gap=52)
    )


    # Principle pictures
    def code_box(x, y, w, h, label, red_line=True):
        o = box(x, y, w, h, INK, "#ffffff")
        o += text(label, x + 24, y + 52, 40, INK, BOLD)
        for i in range(3):
            o += line(x + 28, y + 95 + i * 42, x + w - 60 - i * 40, y + 95 + i * 42, "#9a9a9a", 6, passes=1)
        if red_line:
            o += line(x + 28, y + 95 + 3 * 42, x + w - 210, y + 95 + 3 * 42, RED, 7, dash=True, passes=1)
            o += text("shortcut", x + w - 190, y + 95 + 3 * 42 + 12, 36, RED, BOLD)
        return o


    p1 = svg(title2("Nearby code works", "like an instruction", "An agent can copy what it finds next to the change.",
        code_box(70, 240, 520, 260, "Old code in the file")
        + agent(840, 370, 1.3)
        + curve([(600, 360), (660, 340), (700, 350), (760, 365)], INK, w=5)
        + text("reads it", 630, 320, 36, BLUE)
        + curve([(830, 460), (830, 540), (700, 600), (600, 630)], RED)
        + text("copies it", 860, 560, 40, RED, BOLD)
        + code_box(70, 540, 520, 260, "New code for the ticket")
        + text("Every copy was in the file that already had the shortcut.", 70, 862, 38, INK)))

    p2 = svg(title2("Tests don't show", "how the code was built", "Both ways pass the tests, and one hides a bug.",
        '<g transform="translate(0,-40)">'
        + agent(170, 520, 1.2)
        + box(560, 300, 440, 150, GREEN, GREENBG)
        + text("Front door", 780, 365, 50, INK, BOLD, "middle") + text("tests pass", 780, 420, 40, GREEN, BOLD, "middle")
        + box(560, 560, 440, 150, RED, REDBG)
        + text("Shortcut", 780, 625, 50, INK, BOLD, "middle") + text("tests pass too", 780, 680, 40, GREEN, BOLD, "middle")
        + curve([(240, 470), (330, 400), (430, 375), (548, 375)], GREEN)
        + curve([(240, 570), (330, 620), (430, 635), (548, 635)], RED, dash=True)
        + line(780, 716, 780, 780, RED, 5, passes=1)
        + box(470, 790, 540, 130, RED, "#ffffff")
        + text('but an order typed "audusd"', 740, 845, 38, RED, None, "middle")
        + text("crashes the daily report", 740, 895, 38, RED, None, "middle")
        + "</g>"))


    def bar_row(y, label, n, red, frac):
        c = RED if red else GREEN
        return (text(label, 70, y, 44, INK, BOLD) + dots(100, y + 70, min(n, 14), min(red, 14), r=20, gap=52)
                + (dots(100, y + 125, n - 14, max(red - 14, 0), r=20, gap=52) if n > 14 else "")
                + text(frac, 1010, y + 88, 54, c, BOLD, "end"))


    def dashed_box(x, y, w, h, color):
        pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        return mark("box", "".join(line(*pts[i], *pts[(i + 1) % 4], color, 4, dash=True, passes=1) for i in range(4)),
                    x=x, y=y, w=w, h=h, fill="none")

    p3 = svg(title2("Make the right way", "the easy way", "The overnight ticket needed yesterday's rates.",
        box(70, 310, 320, 170, INK, GREYBG)
        + text("Overnight", 230, 380, 46, INK, BOLD, "middle") + text("report", 230, 435, 46, INK, BOLD, "middle")
        + box(600, 230, 410, 230, GREEN, GREENBG)
        + text("Front door", 805, 292, 48, INK, BOLD, "middle")
        + text("today's rates", 805, 342, 38, GREEN, None, "middle")
        + dashed_box(618, 364, 374, 74, OCHRE_D)
        + text("yesterday's: missing", 805, 413, 36, OCHRE_D, BOLD, "middle")
        + box(600, 530, 410, 160, RED, REDBG)
        + text("Data file", 805, 592, 48, INK, BOLD, "middle")
        + text("today's and yesterday's", 805, 645, 36, RED, None, "middle")
        + curve([(396, 405), (470, 425), (540, 415), (606, 402)], GREEN)
        + text("right way:", 410, 318, 36, GREEN, BOLD) + text("add it", 410, 360, 36, GREEN, BOLD)
        + curve([(396, 450), (470, 520), (520, 600), (588, 610)], RED, dash=True)
        + text("shortcut", 360, 600, 36, RED, BOLD, "end")
        + text("No rule: 7 of 10 runs took the shortcut here.", 70, 770, 38, INK)
        + text("Where the front door had what they needed: 2 of 22.", 70, 815, 36, MUTED)))


    def cell(x, y, copied, total):
        frac = copied / total
        c = RED if copied else GREEN
        o = box(x, y - 44, 260, 60, LINE_C, "#ffffff", sw=3)
        if copied:
            o += mark("bg", f'<rect x="{x + 6}" y="{y - 38}" width="{248 * frac:.0f}" height="48" rx="6" fill="{REDBG}"/>',
                      x=x + 6, y=y - 38, w=round(248 * frac), h=48, fill=REDBG)
        return o + text(f"{copied} of {total}", x + 130, y, 46, c, BOLD, "middle")


    LINE_C = "#bdbdbd"


    def dash_cell(x, y):
        return box(x, y - 44, 260, 60, LINE_C, "#ffffff", sw=3) + text("not tried", x + 130, y - 2, 36, MUTED, None, "middle")


    p4 = svg(title2("Write the rule down,", "then add a check", "Copies of the shortcut in two separate tests.",
        text("My test", 600, 290, 40, INK, BOLD, "middle") + text("Paul Wade's", 880, 290, 40, INK, BOLD, "middle")
        + text("No rule", 70, 390, 44, INK, BOLD) + cell(470, 390, 9, 32) + cell(750, 390, 30, 35)
        + text("Written rule", 70, 500, 44, INK, BOLD) + cell(470, 500, 0, 19) + cell(750, 500, 13, 35)
        + text("Check after", 70, 600, 44, INK, BOLD) + text("the edit", 70, 645, 44, INK, BOLD)
        + cell(470, 620, 0, 19) + cell(750, 620, 4, 35)
        + text("Check that", 70, 730, 44, INK, BOLD) + text("blocks the edit", 70, 775, 44, INK, BOLD)
        + dash_cell(470, 750) + cell(750, 750, 0, 35)
        + text("In Paul Wade's test, blocking the edit before it", 70, 850, 36, INK)
        + text("was written did best. That test used a smaller model.", 70, 893, 36, INK)))


    return {"1-the-trap": one, "2-the-agent": two, "3-results": three, "4-the-bug": four, "5-the-fix": five,
            "p1-nearby-code": p1, "p2-tests": p2, "p3-easy-way": p3, "p4-rule-and-check": p4}


if __name__ == "__main__":
    fonts, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    init(fonts)
    for name, s in build().items():
        open(os.path.join(out, f"trap-{name}.svg"), "w").write(s)
        cairosvg.svg2png(bytestring=s.encode(), write_to=os.path.join(out, f"trap-{name}.png"), output_width=1080)
    print("ok")
