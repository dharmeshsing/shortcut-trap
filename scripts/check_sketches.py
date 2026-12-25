"""Rule-based check for the blog diagrams drawn by make_sketches.py.

Same input, same answer: no AI, no randomness. It redraws the pictures with
make_sketches.DEBUG on, which tags every text, box, line and dot, then checks:

  1. small     text smaller than MIN_PX once the picture is shown at phone width
  2. overlap   text that overlaps other text, a dot or the agent
  3. crossing  text that crosses or comes within LINE_GAP of a line or arrow
               (arrowheads included), or crosses the border of a box
  4. edge      anything off the picture, or text closer than EDGE_PX to the edge
  5. contrast  text whose contrast with what's behind it is below WCAG AA

Usage:
  python3 scripts/check_sketches.py            every picture used on the blog
  python3 scripts/check_sketches.py --all      every picture make_sketches draws
  python3 scripts/check_sketches.py --svg F    tagged SVG files (used by the self-test)
Exit code 1 if any picture fails.
"""
import math, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SIZE = 1080            # pictures are 1080 x 1080
PHONE_PX = 348         # width of the blog's text column on a 390px-wide iPhone
MIN_PX = 11            # smallest text on a phone (Apple's smallest recommended size, 11pt)
EDGE_PX = 40           # keep text this far from the edge, so a crop on social doesn't cut it
BOX_PAD = 6            # text inside a box must clear its wobbly border by this much
LINE_GAP = 8           # a line or arrow must stay this far from the ink of any text
POST = ["1-the-trap", "p1-nearby-code", "p2-tests", "p3-extra-work", "p4-rule-and-check"]
NUM = re.compile(r"-?\d*\.?\d+(?:e-?\d+)?")


# ---------- colour ----------
def lum(hexc):
    h = hexc.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ---------- geometry ----------
def inter(a, b, shrink=0):
    return (min(a[2], b[2]) - shrink > max(a[0], b[0]) + shrink and
            min(a[3], b[3]) - shrink > max(a[1], b[1]) + shrink)


def inside(a, b, pad=0):
    return a[0] >= b[0] + pad and a[1] >= b[1] + pad and a[2] <= b[2] - pad and a[3] <= b[3] - pad


def stroke_points(d):
    """Sample points along the M/L/Q/C paths that line() and curve() draw."""
    pts, cur = [], None
    for cmd, args in re.findall(r"([MLQC])([^MLQCZ]*)", d):
        v = [float(n) for n in NUM.findall(args)]
        if cmd == "M":
            cur = (v[0], v[1]); pts.append(cur)
        elif cmd == "L":
            for i in range(0, len(v), 2):
                p = (v[i], v[i + 1])
                pts += [(cur[0] + (p[0] - cur[0]) * t / 20, cur[1] + (p[1] - cur[1]) * t / 20) for t in range(1, 21)]
                cur = p
        elif cmd == "Q":
            (cx, cy, x, y) = v[:4]
            for t in [k / 30 for k in range(1, 31)]:
                pts.append(((1 - t) ** 2 * cur[0] + 2 * (1 - t) * t * cx + t * t * x,
                            (1 - t) ** 2 * cur[1] + 2 * (1 - t) * t * cy + t * t * y))
            cur = (x, y)
        elif cmd == "C":
            (c1x, c1y, c2x, c2y, x, y) = v[:6]
            for t in [k / 40 for k in range(1, 41)]:
                a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
                pts.append((a * cur[0] + b * c1x + c * c2x + e * x, a * cur[1] + b * c1y + c * c2y + e * y))
            cur = (x, y)
    return pts


# ---------- reading a tagged picture ----------
def read(svg_text):
    root = ET.fromstring(svg_text)
    texts, boxes, solids, strokes, bgs = [], [], [], [], []
    first = root.find("{http://www.w3.org/2000/svg}rect")
    canvas = first.get("fill") if first is not None else "#ffffff"

    def walk(el, dx, dy):
        tf = el.get("transform", "")
        m = re.match(r"translate\(([-\d.]+),\s*([-\d.]+)\)", tf)
        if m:
            dx, dy = dx + float(m.group(1)), dy + float(m.group(2))
        k = el.get("data-k")
        if k == "text":
            x0, y0, x1, y1 = (float(n) for n in el.get("data-bb").split(","))
            if x1 > x0:
                texts.append({"s": el.get("data-s"), "size": float(el.get("data-size")), "bold": el.get("data-bold") == "1",
                              "color": el.get("fill"), "bb": (x0 + dx, y0 + dy, x1 + dx, y1 + dy)})
            return
        if k in ("box", "dot", "obstacle", "bg"):
            x, y, w, h = (float(el.get("data-" + a)) for a in "xywh")
            rect = (x + dx, y + dy, x + w + dx, y + h + dy)
            if k == "box":
                boxes.append({"bb": rect, "fill": el.get("data-fill")})
            elif k == "bg":
                bgs.append({"bb": rect, "fill": el.get("data-fill")})
            else:
                solids.append({"bb": rect, "kind": k})
            return
        if k == "stroke":
            w = float(el.get("data-w", "5"))
            pts = []
            for p in el.iter("{http://www.w3.org/2000/svg}path"):
                pts += [(x + dx, y + dy) for x, y in stroke_points(p.get("d", ""))]
            strokes.append({"pts": pts, "w": w})
            return
        for c in el:
            walk(c, dx, dy)

    walk(root, 0, 0)
    return texts, boxes, solids, strokes, bgs, canvas


def check(svg_text):
    texts, boxes, solids, strokes, bgs, CANVAS = read(svg_text)
    scale = PHONE_PX / SIZE
    problems = []

    def q(t):
        return f'"{t["s"]}"'

    for t in texts:
        px = t["size"] * scale
        if px < MIN_PX:
            problems.append(("small", f'{q(t)} is {px:.1f}px on a phone, below {MIN_PX}px'))

    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if inter(a["bb"], b["bb"], shrink=2):
                problems.append(("overlap", f'{q(a)} overlaps {q(b)}'))
        for s in solids:
            if inter(a["bb"], s["bb"], shrink=2):
                problems.append(("overlap", f'{q(a)} overlaps a {"dot" if s["kind"] == "dot" else "drawing of the agent"}'))

    for t in texts:
        bb = t["bb"]
        for bx in boxes:
            if inter(bb, bx["bb"]) and not inside(bb, bx["bb"], BOX_PAD):
                problems.append(("crossing", f'{q(t)} crosses the border of a box'))
        gap = min((math.hypot(max(bb[0] - x, 0, x - bb[2]), max(bb[1] - y, 0, y - bb[3])) - st["w"] / 2
                   for st in strokes for x, y in st["pts"]), default=1e9)
        if gap < LINE_GAP:
            what = "is crossed by" if gap <= 0 else f"is {gap:.0f}px from"
            problems.append(("crossing", f'{q(t)} {what} a line or arrow, under {LINE_GAP}px'))

    def off(bb):
        return bb[0] < 0 or bb[1] < 0 or bb[2] > SIZE or bb[3] > SIZE

    for t in texts:
        bb = t["bb"]
        if off(bb):
            problems.append(("edge", f'{q(t)} runs off the picture'))
        elif min(bb[0], bb[1], SIZE - bb[2], SIZE - bb[3]) < EDGE_PX:
            gap = min(bb[0], bb[1], SIZE - bb[2], SIZE - bb[3])
            problems.append(("edge", f'{q(t)} is {gap:.0f}px from the edge, under {EDGE_PX}px'))
    for name, items in (("box", boxes), ("shape", solids), ("background", bgs)):
        for it in items:
            if off(it["bb"]):
                problems.append(("edge", f'a {name} runs off the picture'))
    for st in strokes:
        if any(x < 0 or y < 0 or x > SIZE or y > SIZE for x, y in st["pts"]):
            problems.append(("edge", "a line or arrow runs off the picture"))

    for t in texts:
        bb = t["bb"]
        behind = [b["fill"] for b in boxes + bgs if b["fill"] not in (None, "none") and inter(bb, b["bb"])]
        covered = any(inside(bb, b["bb"]) for b in boxes if b["fill"] not in (None, "none"))
        if not covered:
            behind.append(CANVAS)
        px = t["size"] * scale
        large = px >= 24 or (t["bold"] and px >= 18.66)
        need = 3.0 if large else 4.5
        worst = min(behind, key=lambda c: contrast(t["color"], c))
        ratio = contrast(t["color"], worst)
        if ratio < need:
            problems.append(("contrast", f'{q(t)} ({t["color"]} on {worst}) has contrast {ratio:.2f}, below {need}'))

    seen, out = set(), []
    for p in problems:
        if p not in seen:
            seen.add(p); out.append(p)
    return out


def report(name, problems):
    print(f'{"FAIL" if problems else "PASS"}  {name}')
    for rule, msg in problems:
        print(f"      {rule:9s} {msg}")


def main(argv):
    failed = False
    if argv[:1] == ["--svg"]:
        items = [(os.path.basename(f), open(f).read()) for f in argv[1:]]
    else:
        import make_sketches as ms
        ms.DEBUG = True
        ms.init(os.path.join(HERE, "fonts"))
        pics = ms.build()
        names = list(pics) if "--all" in argv else POST
        items = [(n, pics[n]) for n in names]
    for name, svg in items:
        p = check(svg)
        failed |= bool(p)
        report(name, p)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
