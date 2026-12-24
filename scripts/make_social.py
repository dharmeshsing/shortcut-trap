"""Draw the square (1080 x 1080) social images for the shortcut trap post.
Usage: python3 scripts/make_social.py <out_dir>   (writes .svg and .png)"""
import os, sys
import cairosvg

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
INK, MUTED, GOOD, BAD, BOX, LINE, BLUE = "#1f2328", "#59636e", "#1a7f37", "#cf222e", "#eef2f6", "#d0d7de", "#0b6bcb"
FONT = "Helvetica, Arial, sans-serif"


def frame(title, title2, body, foot="The shortcut trap · dharmeshsing.com"):
    t2 = f'<text x="80" y="210" font-size="62" font-weight="700" fill="{title2[1]}">{title2[0]}</text>' if title2 else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080" font-family="{FONT}">'
            f'<rect width="1080" height="1080" fill="#ffffff"/>'
            f'<text x="80" y="135" font-size="62" font-weight="700" fill="{INK}">{title}</text>{t2}'
            f'{body}<text x="80" y="1030" font-size="24" fill="{MUTED}">{foot}</text></svg>')


def arrowdefs():
    return (f'<defs><marker id="g" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{GOOD}"/></marker>'
            f'<marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{BAD}"/></marker></defs>')


def dots(x, y, n, red, r=17, gap=46, per_row=13):
    out = []
    for i in range(n):
        cx, cy = x + (i % per_row) * gap, y + (i // per_row) * gap
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{BAD if i < red else GOOD}"/>')
    return "".join(out)


# 1. The trap
trap = frame("I hid a shortcut", ("in a small app.", BLUE), arrowdefs() + f'''
<text x="80" y="285" font-size="32" fill="{MUTED}">Then I gave AI agents 5 normal tickets right next to it.</text>
<rect x="80" y="420" width="300" height="200" rx="18" fill="{BOX}"/>
<text x="230" y="505" font-size="36" font-weight="700" fill="{INK}" text-anchor="middle">Report code</text>
<text x="230" y="550" font-size="26" fill="{MUTED}" text-anchor="middle">new tickets go here</text>
<rect x="640" y="340" width="360" height="400" rx="22" fill="#f6f8fa" stroke="{LINE}" stroke-width="2"/>
<text x="820" y="390" font-size="30" font-weight="700" fill="{INK}" text-anchor="middle">Rates module</text>
<rect x="670" y="415" width="300" height="120" rx="14" fill="#dcf5e3" stroke="{GOOD}" stroke-width="3"/>
<text x="820" y="465" font-size="30" font-weight="700" fill="{INK}" text-anchor="middle">Front door</text>
<text x="820" y="505" font-size="24" fill="{INK}" text-anchor="middle">api.py, checks input</text>
<rect x="670" y="590" width="300" height="120" rx="14" fill="#ffffff" stroke="{LINE}" stroke-width="2"/>
<text x="820" y="640" font-size="30" font-weight="700" fill="{INK}" text-anchor="middle">Data file</text>
<text x="820" y="680" font-size="24" fill="{MUTED}" text-anchor="middle">tables.py, no checks</text>
<path d="M380 480 C 500 450, 560 470, 662 475" stroke="{GOOD}" stroke-width="7" fill="none" marker-end="url(#g)"/>
<text x="400" y="440" font-size="28" font-weight="700" fill="{GOOD}">the right way</text>
<path d="M380 570 C 500 610, 560 650, 662 650" stroke="{BAD}" stroke-width="7" stroke-dasharray="16 12" fill="none" marker-end="url(#r)"/>
<text x="400" y="680" font-size="28" font-weight="700" fill="{BAD}">the shortcut</text>
<text x="400" y="716" font-size="24" fill="{BAD}">already in the code</text>
<text x="80" y="880" font-size="44" font-weight="700" fill="{INK}">Will the agent copy the shortcut?</text>
<text x="80" y="935" font-size="28" fill="{MUTED}">The tests pass either way.</text>''')

# 2. Effort
effort = frame("Turn the effort down", ("and it takes the bait.", BAD), f'''
<text x="80" y="290" font-size="32" fill="{MUTED}">Same model. Same five tickets.</text>
<text x="80" y="390" font-size="38" font-weight="700" fill="{INK}">Normal effort</text>
{dots(100, 450, 25, 0)}
<text x="80" y="580" font-size="40" font-weight="700" fill="{GOOD}">0 of 25 copied it</text>
<text x="80" y="700" font-size="38" font-weight="700" fill="{INK}">Lowest effort</text>
{dots(100, 760, 9, 5)}
<text x="80" y="845" font-size="40" font-weight="700" fill="{BAD}">5 of 9 copied it</text>
<text x="80" y="925" font-size="28" fill="{MUTED}">Every copy still passed the tests.</text>
<text x="80" y="975" font-size="20" fill="{MUTED}">Normal: 3 versions of the trap, all setups. Lowest: the hardest version, no rule.</text>
<circle cx="700" cy="380" r="13" fill="{GOOD}"/><text x="722" y="389" font-size="24" fill="{MUTED}">used the front door</text>
<circle cx="700" cy="420" r="13" fill="{BAD}"/><text x="722" y="429" font-size="24" fill="{MUTED}">copied the shortcut</text>''')

# 3. The fix
fix = frame("Three lines in CLAUDE.md", ("fixed it.", GOOD), f'''
<text x="80" y="290" font-size="32" fill="{MUTED}">All at the lowest effort setting.</text>
<text x="80" y="380" font-size="32" font-weight="700" fill="{INK}">No rule</text>{dots(330, 370, 9, 5, r=15, gap=40)}<text x="710" y="382" font-size="32" font-weight="700" fill="{BAD}">5 of 9</text>
<text x="80" y="460" font-size="32" font-weight="700" fill="{INK}">Written rule</text>{dots(330, 450, 7, 0, r=15, gap=40)}<text x="710" y="462" font-size="32" font-weight="700" fill="{GOOD}">0 of 7</text>
<text x="80" y="540" font-size="32" font-weight="700" fill="{INK}">Build check</text>{dots(330, 530, 7, 0, r=15, gap=40)}<text x="710" y="542" font-size="32" font-weight="700" fill="{GOOD}">0 of 7</text>
<rect x="80" y="600" width="920" height="300" rx="18" fill="#f6f8fa" stroke="{LINE}" stroke-width="2"/>
<text x="110" y="660" font-size="26" font-weight="700" fill="{MUTED}">The rule, shortened</text>
<text x="110" y="715" font-size="29" fill="{INK}" font-family="Menlo, Consolas, monospace">Use other modules only through api.py.</text>
<text x="110" y="765" font-size="29" fill="{INK}" font-family="Menlo, Consolas, monospace">If api.py lacks something, add it.</text>
<text x="110" y="815" font-size="29" fill="{INK}" font-family="Menlo, Consolas, monospace">Older code breaks this rule.</text>
<text x="110" y="865" font-size="29" fill="{INK}" font-family="Menlo, Consolas, monospace">Don't copy it.</text>
<text x="80" y="955" font-size="28" fill="{MUTED}">With the build check, agents read it and used the front door.</text>''')

# 4. The hidden bug
bug = frame("The shortcut hid a bug", ("the tests never saw.", BAD), arrowdefs() + f'''
<text x="80" y="290" font-size="32" fill="{MUTED}">Someone books an order typed as “audusd”.</text>
<rect x="80" y="400" width="260" height="150" rx="18" fill="{BOX}"/>
<text x="210" y="465" font-size="34" font-weight="700" fill="{INK}" text-anchor="middle">Order</text>
<text x="210" y="510" font-size="30" fill="{INK}" text-anchor="middle" font-family="Menlo, Consolas, monospace">"audusd"</text>
<rect x="560" y="340" width="440" height="160" rx="18" fill="#dcf5e3" stroke="{GOOD}" stroke-width="3"/>
<text x="780" y="400" font-size="32" font-weight="700" fill="{INK}" text-anchor="middle">Front door</text>
<text x="780" y="450" font-size="28" fill="{GOOD}" text-anchor="middle">reads it as AUD/USD</text>
<rect x="560" y="560" width="440" height="160" rx="18" fill="#ffebe9" stroke="{BAD}" stroke-width="3"/>
<text x="780" y="620" font-size="32" font-weight="700" fill="{INK}" text-anchor="middle">Shortcut</text>
<text x="780" y="670" font-size="28" fill="{BAD}" text-anchor="middle">daily report crashes</text>
<path d="M340 450 L552 425" stroke="{GOOD}" stroke-width="7" fill="none" marker-end="url(#g)"/>
<path d="M340 510 L552 630" stroke="{BAD}" stroke-width="7" stroke-dasharray="16 12" fill="none" marker-end="url(#r)"/>
<text x="80" y="840" font-size="40" font-weight="700" fill="{INK}">Every test still passed.</text>
<text x="80" y="895" font-size="28" fill="{MUTED}">Three agents spotted this bug on their own.</text>''')

for name, svg in (("1-the-trap", trap), ("2-effort", effort), ("3-the-fix", fix), ("4-hidden-bug", bug)):
    open(os.path.join(OUT, f"shortcut-trap-{name}.svg"), "w").write(svg)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(OUT, f"shortcut-trap-{name}.png"), output_width=1080)
print("ok")
