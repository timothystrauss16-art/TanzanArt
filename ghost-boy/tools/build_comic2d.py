"""Ghost Boy Issue #1 'Seat Next to Me' as a 2D comic: 1080x1920 SVG pages -> JPG (Playwright)."""
import os, re, sys, itertools
sys.path.insert(0, os.path.dirname(__file__))
import build_finals as bf
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = R + '/comic2d'; os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
INK = '#1a1524'
_n = itertools.count()

def fig(char, view, expr, x, y, w, h, vb='10 -80 380 440', flip=False):
    defs, g, _, _ = bf.FIGS[char](view, expr)
    p = f'f{next(_n)}_'
    body = defs + g
    body = re.sub(r'id="([^"]+)"', lambda m: f'id="{p}{m.group(1)}"', body)
    body = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{p}{m.group(1)})', body)
    body = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{p}{m.group(1)}"', body)
    inner = f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{vb}" overflow="visible">{body}</svg>'
    if flip:
        inner = f'<g transform="translate({2*x+w} 0) scale(-1 1)">{inner}</g>'
    return inner

def classroom(x, y, w, h, tone='day', door=False):
    wall = {'day': '#f2dcb8', 'warm': '#f6c99a', 'dusk': '#d9a98f'}[tone]
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h*.72}" fill="{wall}"/>'
    s += f'<rect x="{x}" y="{y+h*.72}" width="{w}" height="{h*.28}" fill="#c58a52"/>'
    s += f'<rect x="{x+w*.12}" y="{y+h*.1}" width="{w*.76}" height="{h*.26}" rx="6" fill="#2f6b57" stroke="#8a5a2b" stroke-width="10"/>'
    s += f'<path d="M{x+w*.2} {y+h*.2} q40 -14 80 0 t90 0" stroke="#e9f2ec" stroke-width="5" fill="none" opacity=".7"/>'
    if door:
        s += f'<rect x="{x+w*.74}" y="{y+h*.38}" width="{w*.2}" height="{h*.34}" fill="#8a5a2b" stroke="{INK}" stroke-width="6"/>'
    s += f'<line x1="{x}" y1="{y+h*.72}" x2="{x+w}" y2="{y+h*.72}" stroke="{INK}" stroke-width="5"/>'
    return s

def desk(x, y, w):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="4" fill="#e2b980" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="{x+20}" y="{y+26}" width="14" height="90" fill="#6b4a2b" stroke="{INK}" stroke-width="4"/>'
            f'<rect x="{x+w-34}" y="{y+26}" width="14" height="90" fill="#6b4a2b" stroke="{INK}" stroke-width="4"/>')

def bubble(x, y, w, text, tail=(0, 0), size=44, caption=False):
    lines = text.split('\n'); w = max(w, int(max(len(l) for l in lines) * size * 0.64) + 50); x = max(M + 16, min(x, W - M - 16 - w)); h = len(lines) * (size + 14) + 36
    fill = '#fff4c4' if caption else '#ffffff'
    rx = 6 if caption else 36
    s = ''
    if not caption and tail != (0, 0):
        tx, ty = tail
        s += f'<path d="M{x+w/2-26} {y+h-6} L{tx} {ty} L{x+w/2+30} {y+h-6}Z" fill="{fill}" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="6"/>'
    if not caption and tail != (0, 0):
        s += f'<rect x="{x+w/2-22}" y="{y+h-10}" width="50" height="10" fill="{fill}"/>'
    for i, l in enumerate(lines):
        s += (f'<text x="{x+w/2}" y="{y+18+size+i*(size+14)}" text-anchor="middle" font-family="Comic Neue, Comic Sans MS, DejaVu Sans" '
              f'font-weight="700" font-size="{size}" fill="{INK}">{l}</text>')
    return s

def panel(x, y, w, h, content):
    cid = f'c{next(_n)}'
    return (f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#{cid})">{content}</g>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#halftone)" opacity=".18"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="12"/>')

def page(content, n):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
            '<defs><pattern id="halftone" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="7" cy="7" r="3" fill="#1a1524"/></pattern></defs>'
            f'<rect width="{W}" height="{H}" fill="#fbf3e2"/>{content}'
            f'<text x="{W-44}" y="{H-30}" text-anchor="end" font-family="DejaVu Sans" font-weight="700" font-size="28" fill="{INK}">GHOST BOY #1  ·  {n}</text></svg>')

M = 40; PW = W - 2 * M
def rows(n=3, top=40, bot=80):
    gap = 24; h = (H - top - bot - gap * (n - 1)) // n
    return [(M, top + i * (h + gap), PW, h) for i in range(n)]

pages = []
# COVER
cv = f'<rect width="{W}" height="{H}" fill="#1b2556"/>'
cv += '<circle cx="540" cy="900" r="520" fill="#e5566f" opacity=".35"/>'
cv += f'<rect x="0" y="0" width="{W}" height="{H}" fill="url(#halftone)" opacity=".10"/>'
cv += fig('jt', 'front', 'shy', 120, 560, 520, 900, vb='0 -90 400 760')
cv += fig('rc', 'front', 'teasing', 470, 600, 520, 900, vb='0 -90 400 760')
cv += f'<text x="540" y="250" text-anchor="middle" font-family="DejaVu Serif" font-weight="700" font-size="140" fill="#fff4e6" stroke="{INK}" stroke-width="10" paint-order="stroke">GHOST BOY</text>'
cv += f'<rect x="120" y="300" width="840" height="84" rx="8" fill="#ffd84d" stroke="{INK}" stroke-width="6"/><text x="540" y="360" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="42" fill="{INK}">ISSUE #1 · SEAT NEXT TO ME</text>'
cv += f'<text x="540" y="1770" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="40" fill="#fff4e6">Before the ghost, there was a boy.</text>'
cv += f'<text x="540" y="1830" text-anchor="middle" font-family="DejaVu Sans" font-size="30" fill="#ffb3c0">Act 1 · swipe →</text>'
pages.append(cv)

# PAGE 2
r = rows()
p = ''
a = classroom(*r[0]) + desk(300, r[0][1]+470, 520) + fig('jt', 'front', 'smile', 400, r[0][1]+210, 300, 400, vb='60 -80 280 440')
p += panel(*r[0], a + bubble(60, r[0][1]+30, 330, 'I was fifteen.', caption=True))
a = classroom(*r[1], tone='warm') + fig('jt', 'front', 'shy', 300, r[1][1]+30, 480, 560)
p += panel(*r[1], a + bubble(60, r[1][1]+30, 440, 'Same seat. Same quiet.\nEvery single day.', caption=True, size=38))
a = classroom(*r[2]) + desk(120, r[2][1]+300, 840) + fig('jt', 'tq', 'smile', 230, r[2][1]+20, 250, 340, vb='60 -80 280 440') + '<rect x="620" y="%d" width="90" height="70" rx="12" fill="#e5566f" stroke="%s" stroke-width="5"/>' % (r[2][1]+330, INK)
p += panel(*r[2], a + bubble(500, r[2][1]+30, 480, "I'd saved the seat\nnext to me. For nobody.", caption=True, size=38))
pages.append(p)

# PAGE 3
p = ''
a = classroom(*r[0], door=True) + fig('rc', 'tq', 'smile', 60, r[0][1]+40, 360, 520) + fig('jt', 'front', 'shy', 640, r[0][1]+140, 280, 400, vb='60 -80 280 440')
p += panel(*r[0], a + bubble(60, r[0][1]+16, 420, 'Then she walked in.', caption=True, size=40))
a = classroom(*r[1], tone='warm') + fig('rc', 'front', 'teasing', 100, r[1][1]+10, 460, 560) + fig('jt', 'front', 'nervous', 700, r[1][1]+190, 280, 360, vb='60 -80 280 440')
p += panel(*r[1], a + bubble(500, r[1][1]+30, 460, '"Is this seat\ntaken?"', tail=(420, r[1][1]+260), size=48))
a = classroom(*r[2]) + fig('jt', 'front', 'nervous', 380, r[2][1]+10, 520, 540) + fig('rc', 'tq', 'smile', 20, r[2][1]+120, 300, 380, vb='60 -80 280 440')
p += panel(*r[2], a + bubble(90, r[2][1]+26, 380, '"N-no! Go\nahead."', tail=(640, r[2][1]+250), size=48))
pages.append(p)

# PAGE 4
p = ''
a = classroom(*r[0], tone='warm') + desk(110, r[0][1]+350, 860) + fig('jt', 'tq', 'shy', 250, r[0][1]+40, 300, 400, vb='60 -80 280 440') + fig('rc', 'tq', 'smile', 600, r[0][1]+40, 300, 400, vb='60 -80 280 440', flip=True)
p += panel(*r[0], a + bubble(50, r[0][1]+20, 980, 'She sat next to me, and the whole\nworld got quieter, in a good way.', caption=True, size=34))
a = classroom(*r[1], tone='warm') + fig('rc', 'front', 'laugh', 200, r[1][1]-10, 640, 620)
p += panel(*r[1], a + bubble(660, r[1][1]+30, 320, 'Ha-ha!', tail=(0, 0), size=58))
a = classroom(*r[2], tone='warm') + fig('jt', 'front', 'love', 280, r[2][1]-10, 520, 580)
p += panel(*r[2], a + bubble(50, r[2][1]+30, 440, 'I looked at my desk.\nI was in love.', caption=True, size=38))
pages.append(p)

# PAGE 5
p = ''
a = classroom(*r[0], tone='dusk') + f'<text x="540" y="{r[0][1]+300}" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="120" fill="#e5566f" stroke="{INK}" stroke-width="6" paint-order="stroke">RIIING!</text>' + fig('rc', 'front', 'smile', 300, r[0][1]+330, 220, 300, vb='60 -80 280 440') + fig('jt', 'front', 'shy', 580, r[0][1]+330, 220, 300, vb='60 -80 280 440')
p += panel(*r[0], a + bubble(50, r[0][1]+20, 400, 'The bell.', caption=True))
a = classroom(*r[1], tone='dusk', door=True) + fig('rc', 'tq', 'teasing', 80, r[1][1]+10, 460, 560) + fig('jt', 'front', 'shy', 700, r[1][1]+220, 250, 330, vb='60 -80 280 440')
p += panel(*r[1], a + bubble(480, r[1][1]+30, 500, '"See you tomorrow,\nJay-Tee!"', tail=(330, r[1][1]+230), size=46))
a = classroom(*r[2], tone='dusk') + desk(260, r[2][1]+330, 560) + fig('jt', 'tq', 'shy', 420, r[2][1]+30, 240, 330, vb='60 -80 280 440') + f'<rect x="700" y="{r[2][1]+300}" width="90" height="72" rx="12" fill="#e5566f" stroke="{INK}" stroke-width="5"/>'
p += panel(*r[2], a + bubble(50, r[2][1]+20, 560, 'I never told her.\nI just kept the seat.', caption=True, size=42))
pages.append(p)

# END
en = f'<rect width="{W}" height="{H}" fill="#1b2556"/><rect width="{W}" height="{H}" fill="url(#halftone)" opacity=".10"/>'
en += f'<text x="540" y="760" text-anchor="middle" font-family="DejaVu Serif" font-weight="700" font-size="110" fill="#fff4e6" stroke="{INK}" stroke-width="8" paint-order="stroke">TO BE</text><text x="540" y="920" text-anchor="middle" font-family="DejaVu Serif" font-weight="700" font-size="100" fill="#fff4e6" stroke="{INK}" stroke-width="8" paint-order="stroke">CONTINUED…</text>'
en += '<text x="540" y="1100" text-anchor="middle" font-family="DejaVu Sans" font-weight="700" font-size="48" fill="#ffb3c0">Issue #2: ALMOST</text><text x="540" y="1180" text-anchor="middle" font-family="DejaVu Sans" font-size="38" fill="#fff4e6">Follow Ghost Boy</text>'
pages.append(en)

for i, c in enumerate(pages, 1):
    open(f'{OUT}/issue01-p{i:02d}.svg', 'w').write(page(c, i))
print(len(pages))
