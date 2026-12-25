"""Self-test for check_sketches.py: one picture broken on purpose for each rule,
plus one clean picture. Each broken picture must fail its own rule, and the
clean one must pass. Run: python3 scripts/test_check_sketches.py"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_sketches as ms
import check_sketches as cs

ms.DEBUG = True
ms.init(os.path.join(HERE, "fonts"))
T, B, INK = ms.text, ms.BOLD, ms.INK
# "crossing-touch": a 6px line whose edge passes 3px under the label's lowest ink,
# touching distance but not crossing it (the case of "the right way" and its arrowhead)
NEAR = B.bounds("almost touching", 150, 500, 50)[3] + 3 + 3
TOUCH = (f'<g data-k="stroke" data-w="6"><path d="M100,{NEAR:.1f} L700,{NEAR:.1f}" stroke="{ms.GREEN}" '
         f'stroke-width="6" fill="none"/></g>')


def pic(body):
    # no footer: the real footer is small on purpose, and would muddy the test
    return ms.svg(body, foot=False)


clean = pic(T("A clean picture", 70, 140, 70, INK, B) + ms.box(70, 300, 400, 200, ms.GREEN, ms.GREENBG)
            + T("Inside the box", 270, 410, 44, INK, B, "middle"))

broken = {
    "small": pic(T("A clean picture", 70, 140, 70, INK, B) + T("tiny text", 70, 400, 24, INK)),
    "overlap": pic(T("A clean picture", 70, 140, 70, INK, B) + T("first label", 70, 400, 50, INK)
                   + T("second label", 120, 410, 50, INK)),
    "crossing": pic(T("A clean picture", 70, 140, 70, INK, B) + ms.box(300, 300, 400, 200, ms.RED, ms.REDBG)
                    + T("half in, half out", 150, 420, 50, INK, B)),
    "crossing-arrow": pic(T("A clean picture", 70, 140, 70, INK, B) + T("label under an arrow", 150, 500, 50, INK, B)
                          + ms.curve([(100, 480), (300, 470), (500, 490), (700, 485)], ms.GREEN)),
    # a label whose ink comes within 2px of an arrowhead without crossing it
    "crossing-touch": pic(T("A clean picture", 70, 140, 70, INK, B) + T("almost touching", 150, 500, 50, INK, B) + TOUCH),
    "edge": pic(T("A clean picture", 70, 140, 70, INK, B) + T("this runs off the side", 800, 500, 50, INK, B)),
    "edge-margin": pic(T("A clean picture", 70, 140, 70, INK, B) + T("too close", 12, 500, 50, INK, B)),
    "contrast": pic(T("A clean picture", 70, 140, 70, INK, B) + T("pale grey text", 70, 500, 50, "#c9c9c9", B)),
}

ok = True
p = cs.check(clean)
print(("PASS" if not p else "FAIL") + "  clean picture passes" + ("" if not p else f": {p}"))
ok &= not p
for name, svg in broken.items():
    rule = name.split("-")[0]
    rules = {r for r, _ in cs.check(svg)}
    hit = rule in rules
    print(("PASS" if hit else "FAIL") + f"  {name}: flagged {sorted(rules) or 'nothing'}")
    ok &= hit
print("all good" if ok else "SELF-TEST FAILED")
sys.exit(0 if ok else 1)
