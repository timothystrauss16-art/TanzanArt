#!/usr/bin/env python3
"""Final-draft sheets for the three picked designs: Jay-Tee B, Rachel A, Death A.

Run:  python3 -I tools/build_finals.py
Output: sheets/*.svg, characters/final/*-layered.svg, lineup.html

Builds on build_characters.py (same palettes, same layers). Adds: more expressions,
a three-quarter turn, a side view, a ghost-face transformation pair, Death 'states'.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_characters as bc  # noqa: E402
from build_characters import P, E, mirror, lg, rg, grain_defs, INK, LILAC, esc, wrap  # noqa: E402

ROOT = bc.ROOT
SHEETS = os.path.join(ROOT, 'sheets')
FINAL = os.path.join(ROOT, 'characters', 'final')

TURN = 0  # 0 front, 1 three-quarter (read by face_ex)

GAZE = {'shy': (-7, 6), 'devastated': (0, 8), 'nervous': (5, -1), 'tired': (0, 3)}
ESCALE = {'determined': .78, 'tired': .8, 'love': 1.06, 'devastated': .92}
BROW = {'shy': (-4, 2, 2), 'nervous': (-10, 0, 4), 'devastated': (-11, 2, 0), 'determined': (7, -4, -2),
        'love': (-2, 0, 2), 'tired': (0, 3, -2), 'teasing': (0, 0, 0)}
HEART = 'M0 4 C-7 -2 -6 -9 0 -5 C6 -9 7 -2 0 4Z'
DROP = 'M0 -9 C6 -1 8 4 0 8 C-8 4 -6 -1 0 -9Z'


def face_ex(c, e, expr):
    """Like build_characters.face, with more expressions and an optional 3/4 turn."""
    cx, fy = 200, e.get('fy', 205)
    rx, ry = e['frx'], e['fry']
    ex, erx, ery = e['edx'], e['erx'], e['ery']
    ey = fy + e.get('eoy', 0)
    my = fy + ry * 0.56
    gx, gy = GAZE.get(expr, (0, 0))
    ery2 = ery * ESCALE.get(expr, 1)
    pre, feat = [], []
    if e.get('ears'):
        for sx in (-1, 1):
            pre.append(E(cx + sx * rx, fy + 10, 15, 21, 'url(#@skin)', 3))
    pre.append(f'<g id="face">{E(cx, fy, rx, ry, "url(#@skin)", 3.5)}</g>')
    if e.get('nose', True):
        feat.append(f'<path d="M{cx-5} {fy+ry*.27} Q{cx+1} {fy+ry*.4} {cx+8} {fy+ry*.29}" fill="none" '
                    f'stroke="{c["skin_shade"]}" stroke-width="3.5" stroke-linecap="round"/>')
    cheek_op = .6 if expr in ('shy', 'love') else .42
    for sx in (-1, 1):
        feat.append(f'<ellipse cx="{cx+sx*rx*.68}" cy="{fy+ry*.38}" rx="{e.get("cheek",21)}" ry="12" '
                    f'fill="#e66a78" opacity="{cheek_op if e.get("cheek",21) else 0}"/>')
    eyes = []
    for sx in (-1, 1):
        x = cx + sx * ex
        arc = expr == 'laugh' or (expr == 'teasing' and sx == 1)
        if arc:
            amp = erx * 1.25 if expr == 'laugh' else erx * .8
            eyes.append(f'<path d="M{x-erx*1.05} {ey+6} Q{x} {ey-amp} {x+erx*1.05} {ey+6}" fill="none" '
                        f'stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>')
        else:
            g = f'<g transform="translate({gx},{gy})">'
            g += f'<ellipse cx="{x}" cy="{ey}" rx="{erx}" ry="{ery2}" fill="#150d1c"/>'
            g += f'<circle cx="{x+erx*.32}" cy="{ey-ery2*.34}" r="{erx*.36}" fill="#fff"/>'
            if expr == 'love':
                g += (f'<g transform="translate({x-erx*.28},{ey+ery2*.38}) scale({erx/9:.2f})">'
                      f'<path d="{HEART}" fill="#ff7096"/></g>')
            else:
                g += f'<circle cx="{x-erx*.3}" cy="{ey+ery2*.42}" r="{erx*.19}" fill="{LILAC}"/>'
            g += '</g>'
            eyes.append(g)
            if expr == 'tired' or e.get('lid'):
                eyes.append(f'<path d="M{x-erx-1} {ey-ery2*.1} Q{x} {ey-ery2*.8} {x+erx+1} {ey-ery2*.1}" '
                            f'fill="{c["skin"]}" stroke="{INK}" stroke-width="2.5"/>')
            if expr == 'determined':
                ix, ox = x - sx * (erx + 3), x + sx * (erx + 3)
                eyes.append(f'<path d="M{ix} {ey-ery2*.05} L{ox} {ey-ery2*1.0} L{ox} {ey-ery-6} L{ix} {ey-ery-6}Z" '
                            f'fill="{c["skin"]}"/>'
                            f'<path d="M{ix} {ey-ery2*.05} L{ox} {ey-ery2*1.0}" stroke="{INK}" stroke-width="3" '
                            f'stroke-linecap="round"/>')
        if e.get('brow', True):
            bw = e.get('brow_w', 6)
            idy, ody, la = BROW.get(expr, (0, 0, 0))
            if expr == 'laugh':
                la = erx + 14 - (ery + 12)
            if expr == 'teasing' and sx == -1:
                la, idy, ody = 8, -2, -6
            lift = ery + 12 + la
            ox_, ix_ = x + sx * (erx + 5), x - sx * (erx + 5)
            eyes.append(f'<path d="M{ox_} {ey-lift+4+ody} Q{x} {ey-lift-8+(idy+ody)/2} {ix_} {ey-lift+2+idy}" '
                        f'fill="none" stroke="{c["hair"]}" stroke-width="{bw}" stroke-linecap="round"/>')
    feat.append(f'<g id="eyes">{"".join(eyes)}</g>')
    ink = e.get('mouth_c', INK)
    if e.get('mouth') == 'flat':
        m = f'<path d="M{cx-20} {my+4} L{cx+20} {my+4}" stroke="{ink}" stroke-width="4.5" stroke-linecap="round"/>'
    elif expr == 'laugh':
        m = (f'<path d="M{cx-34} {my-8} Q{cx} {my+46} {cx+34} {my-8} Z" fill="#5a1a26" stroke="{INK}" stroke-width="3.5" '
             f'stroke-linejoin="round"/>'
             f'<path d="M{cx-30} {my-6} Q{cx} {my+8} {cx+30} {my-6} L{cx+26} {my+4} Q{cx} {my+15} {cx-26} {my+4}Z" fill="#fff"/>'
             f'<ellipse cx="{cx}" cy="{my+22}" rx="14" ry="8" fill="#d9677a"/>')
    else:
        d = {
            'shy': f'M{cx-14} {my+1} Q{cx+2} {my+11} {cx+16} {my-1}',
            'nervous': f'M{cx-22} {my+5} q8 -9 14 0 t14 0 t14 0',
            'love': f'M{cx-24} {my-2} Q{cx} {my+22} {cx+24} {my-2}',
            'devastated': f'M{cx-15} {my+9} Q{cx} {my-1} {cx+15} {my+9}',
            'determined': f'M{cx-18} {my+4} Q{cx} {my+8} {cx+18} {my+1}',
            'teasing': f'M{cx-16} {my+3} Q{cx+6} {my+16} {cx+26} {my-8}',
            'tired': f'M{cx-18} {my+2} Q{cx} {my+13} {cx+20} {my}',
        }.get(expr, f'M{cx-22} {my} Q{cx} {my+17} {cx+22} {my}')
        if e.get('mouth') == 'tired' and expr == 'smile':
            d = f'M{cx-18} {my+2} Q{cx} {my+13} {cx+20} {my}'
        m = f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="4.5" stroke-linecap="round"/>'
    feat.append(f'<g id="mouth">{m}</g>')
    if expr == 'nervous':
        feat.append(f'<g transform="translate({cx+rx*.86},{fy-ry*.3})"><path d="{DROP}" fill="#bfe6ff" '
                    f'stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/></g>')
    if expr == 'devastated':
        feat.append(f'<g transform="translate({cx-ex-2},{ey+ery2+22})"><path d="{DROP}" fill="#bfe6ff" '
                    f'stroke="{INK}" stroke-width="2.5" stroke-linejoin="round" transform="scale(.8)"/></g>')
    inner = ''.join(feat)
    if TURN:
        inner = f'<g id="features" transform="translate(24,0) translate(200,0) scale(.9,1) translate(-200,0)">{inner}</g>'
    else:
        inner = f'<g id="features">{inner}</g>'
    return ''.join(pre) + inner


bc.face = face_ex  # jt_head / rc_head look face() up in module globals


# ---------- profile heads ----------
def profile_head(c, kind, expr='smile'):
    """Head facing right. kind: 'jt' (curly hair, hood down) or 'rc' (puff bun)."""
    s = []
    if kind == 'rc':
        s.append(f'<g id="hair-back">{E(112, 84, 52, 46, "url(#@hair)", 3.5)}</g>')
    s.append(bc.neck(c).replace('M176 312', 'M168 312').replace('L224 312', 'L214 312'))
    s.append(E(290, 226, 15, 17, 'url(#@skin)', 3.5))  # nose, drawn first so the face covers its inner outline
    s.append(E(176, 220, 15, 22, 'url(#@skin)', 3))    # ear
    s.append(f'<g id="face">{E(190, 205, 92, 108, "url(#@skin)", 3.5)}</g>')
    eye_open = expr not in ('laugh',)
    feat = f'<ellipse cx="258" cy="252" rx="16" ry="10" fill="#e66a78" opacity=".42"/>'
    if eye_open:
        feat += ('<ellipse cx="248" cy="204" rx="14" ry="22" fill="#150d1c"/>'
                 '<circle cx="253" cy="196" r="5" fill="#fff"/>'
                 f'<circle cx="243" cy="214" r="2.8" fill="{LILAC}"/>')
    else:
        feat += f'<path d="M232 210 Q248 190 266 210" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>'
    bw = 6 if kind == 'jt' else 4.5
    feat += (f'<path d="M232 170 Q250 158 268 168" fill="none" stroke="{c["hair"]}" stroke-width="{bw}" '
             f'stroke-linecap="round"/>')
    if expr == 'laugh':
        feat += (f'<path d="M262 258 Q286 262 292 250 Q282 282 262 276Z" fill="#5a1a26" stroke="{INK}" stroke-width="3" '
                 f'stroke-linejoin="round"/>')
    else:
        feat += f'<path d="M268 262 Q282 272 292 258" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
    s.append(f'<g id="eyes-mouth">{feat}</g>')
    if kind == 'jt':
        circles = [(104, 146, 34), (146, 108, 38), (194, 98, 38), (240, 110, 34), (126, 190, 24)]
        h = '<g id="hair">'
        h += ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#@hair)" stroke="{INK}" stroke-width="3.5"/>'
                     for x, y, r in circles)
        h += ''.join(f'<circle cx="{x}" cy="{y}" r="{r-2}" fill="url(#@hair)"/>' for x, y, r in circles)
        h += P('M120 170 Q190 120 262 150 Q252 172 196 158 Q146 160 120 196Z', 'url(#@hair)', 0)
        h += '</g>'
        s.append(h)
        s.append('<g transform="translate(34,10) scale(.82)">' + bc.curl() + '</g>')
        s.append(bc.hood_down(c).replace('M122 338', 'M112 338'))
    else:
        s.append('<g id="hair">' + P('M96 190 C92 110 146 94 192 96 C240 96 276 128 272 170 C252 148 226 142 204 150 '
                                    'C176 160 128 150 108 178Z', 'url(#@hair)', 3.5)
                 + P('M82 70 C90 36 140 34 160 58 C140 56 124 68 118 86 C102 96 86 90 82 70Z', 'url(#@hair)', 0) + '</g>')
    return f'<g id="head">{"".join(s)}</g>'


def squeeze(s, k, shift=0):
    return f'<g transform="translate({shift},0) translate(200,0) scale({k},1) translate(-200,0)">{s}</g>'


def side_shoes(c):
    sh = bc.shoe(c['shoe'], c['shoe_acc'])
    one = f'<g transform="translate(-30,0)">{mirror(sh)}</g>'
    return f'<g id="shoes"><g transform="translate(-10,0)" opacity=".85">{one}</g>{one}</g>'


# ---------- figure builders: return (defs, group, top, bottom) ----------
def jt_fig(view, expr='smile'):
    global TURN
    c = bc.JT_COLORS
    legs, shoes, torso, arms = bc.jt_body(c)
    if view == 'front':
        TURN = 0
        g = legs + shoes + torso + arms + bc.bighead(bc.jt_head(c, 'B', expr))
    elif view == 'tq':
        TURN = 1
        body = squeeze(legs + shoes + torso + arms, .9, 6)
        g = body + bc.bighead(bc.jt_head(c, 'B', expr))
    else:
        body = squeeze(legs, .6) + side_shoes(c) + squeeze(torso, .6) + squeeze(arms, .6, 4)
        g = body + bc.bighead(profile_head(c, 'jt', expr))
    TURN = 0
    return bc.jt_defs(c), g, -85, 650


def rc_fig(view, expr='smile'):
    global TURN
    c = bc.RC['A']
    legs, shoes, torso, arms = bc.rc_body(c, 'A')
    if view == 'front':
        TURN = 0
        g = legs + shoes + torso + arms + bc.bighead(bc.rc_head(c, 'A', expr))
    elif view == 'tq':
        TURN = 1
        g = squeeze(legs + shoes + torso + arms, .9, 6) + bc.bighead(bc.rc_head(c, 'A', expr))
    else:
        g = (squeeze(legs, .6) + side_shoes(c) + squeeze(torso, .6) + squeeze(arms, .6, 4)
             + bc.bighead(profile_head(c, 'rc', expr)))
    TURN = 0
    return bc.rc_defs(c, 'A'), g, -85, 650


def death_fig(view='front', rot=0, void_dy=0, aura=.34, rim=0):
    k, vx, vrx, vry = {'front': (1, 0, 86, 108), 'tq': (.9, 26, 70, 108), 'side': (.66, 54, 42, 104)}[view]
    aura_e = f'<ellipse cx="200" cy="230" rx="186" ry="450" fill="url(#@aura)" opacity="{aura}"/>'
    coat = ('<g id="torso">'
            + P('M120 112 Q200 86 280 112 Q298 300 334 640 Q200 672 66 640 Q102 300 120 112 Z', 'url(#@coat)', 3.5)
            + '<path d="M278 118 Q296 300 332 636" fill="none" stroke="#b79cff" stroke-opacity=".55" stroke-width="3.5"/>'
            + '<path d="M200 128 L200 650" stroke="#1a1828" stroke-width="3" opacity=".7"/></g>')
    sleeves = ('<g id="arms">' + P('M122 114 Q64 220 74 380 Q100 402 134 384 Q134 250 156 144Z', 'url(#@coat)', 3.5)
               + mirror(P('M122 114 Q64 220 74 380 Q100 402 134 384 Q134 250 156 144Z', 'url(#@coat)', 3.5)) + '</g>')
    hood = ('<g id="hood">'
            + P('M200 -190 C294 -190 334 -92 324 4 C318 64 292 114 262 128 L138 128 C108 114 82 64 76 4 C66 -92 106 -190 200 -190 Z',
                'url(#@hoodD)', 3.5)
            + '<path d="M300 -120 C326 -70 326 -10 306 56" fill="none" stroke="#b79cff" stroke-opacity=".6" stroke-width="3.5"/>'
            + f'<ellipse cx="{200+vx}" cy="{-18+void_dy}" rx="{vrx}" ry="{vry}" fill="url(#@void)" stroke="#3b2f66" stroke-width="2.5"/>'
            + (f'<ellipse cx="{200+vx}" cy="{-18+void_dy}" rx="{vrx-6}" ry="{vry-6}" fill="none" stroke="#b79cff" '
               f'stroke-opacity="{rim}" stroke-width="3"/>' if rim else '')
            + '</g>')
    shadow = '<ellipse cx="200" cy="650" rx="150" ry="16" fill="#000" opacity=".35"/>'
    head = f'<g id="head"><g transform="rotate({rot} 200 110)">{hood}</g></g>'
    body = squeeze(coat + sleeves, k, 4 if view == 'tq' else 0)
    return bc.death_a_defs(), shadow + aura_e + body + head, -192, 660


FIGS = {'jt': jt_fig, 'rc': rc_fig}


# ---------- sheet pieces ----------
def uniq(s, tag):
    """Make layer ids unique per view: id="head" -> id="front-head" (gradient ids live only in defs)."""
    return re.sub(r'(?<![\w-])id="([a-z][a-z-]*)"', lambda m: f'id="{tag}-{m.group(1)}"', s)


def head_tile(char, expr, x, y, w, h):
    if char == 'dt':
        return ''
    defs, g, top, bot = FIGS[char]('front', expr)
    return (f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="10 -80 380 440">'
            f'{uniq(g, "e-"+expr)}</svg>')


def panel(x, y, w, h, label):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#fffaf2" stroke="{INK}" stroke-width="2"/>'
            f'<text x="{x+16}" y="{y+26}" font-size="14" fill="#7a6577">{esc(label)}</text>')


CFG = {
    'jt': dict(
        file='jay-tee-final-sheet.svg', name='JAY-TEE', opt='Option B, "Hood Down, Older Teen"',
        pitch='The living teen who becomes Ghost Boy. Locked outfit (navy varsity, striped cuffs, red #21, shorts, sneakers), natural curls, the signature curl on top.',
        exprs=[('shy', 'shy'), ('laugh', 'laughing'), ('nervous', 'nervous'), ('love', 'in love'),
               ('devastated', 'devastated (restrained)'), ('determined', 'determined')],
        palette=[('Skin', '#8c5a3c'), ('Hair', '#1d1420'), ('Hood', '#c93a58'), ('Jacket', '#1b2556'),
                 ('Hoodie', '#c8344f'), ('Glint', '#c7b2ff')],
        notes=['Same outfit as Ghost Boy, so the transformation reads: skin drains, hood goes up, curl stays.',
               'Devastated is restrained on purpose: downcast eyes, one small tear, no open crying.',
               'The crash and his death are never shown. These faces are all that is needed for those scenes.',
               'Honest limit: 3/4 and side views are built by turning the head and squeezing the body, not redrawn. A painted pass should redraw them.']),
    'rc': dict(
        file='rachel-final-sheet.svg', name='RACHEL', opt='Option A, "Sunshine Scarf"',
        pitch='His first love and friend first. Yellow scarf and a puff bun are the signature items, easy to carry into the ghost episodes as a motif.',
        exprs=[('teasing', 'teasing'), ('shy', 'shy'), ('laugh', 'laughing'), ('tired', 'tired and happy'),
               ('love', 'in love'), ('nervous', 'nervous')],
        palette=[('Skin', '#b57a55'), ('Hair', '#24161c'), ('Scarf', '#f2b632'), ('Top', '#efe3cd'),
                 ('Jeans', '#456fa3'), ('Shoes', '#fbf8f4')],
        notes=['Motif: the yellow scarf. It can drift through a ghost scene as the one warm colour.',
               'Same proportions and head-to-body ratio as Jay-Tee so they stand together cleanly.',
               'Teasing = one brow up, side smile, one eye in a wink. Tired and happy = heavy lids, soft smile.',
               'Honest limit: 3/4 and side views are built by turning the head and squeezing the body, not redrawn.']),
    'dt': dict(
        file='death-final-sheet.svg', name='DEATH', opt='Option A, "Hooded Silhouette"',
        pitch='Tall, faceless, in a long hooded coat with a soft lilac glow. The rounded hood echoes Ghost Boy\'s hood. Not horror.',
        exprs=[],
        palette=[('Coat', '#20202e'), ('Hood', '#34304f'), ('Void', '#0b0912'), ('Glow', '#b79cff'), ('Rim', '#3b2f66')],
        notes=['No face, so the acting is in the hood tilt and the glow. States on this sheet are what to animate between.',
               'Lilac is Ghost Boy\'s glint colour: the only link between them, so keep it.',
               'Safe for platforms: no face, no body detail, nothing graphic. Light and silence carry the scene.',
               'Honest limit: very little acting range by design. If a scene needs more, Option C (Tired & Kind) is the fallback.']),
}

DEATH_STATES = [('still', dict()), ('head tilt', dict(rot=-14)), ('head lowered', dict(rot=10, void_dy=16)),
                ('glow low', dict(aura=.16)), ('glow rising', dict(aura=.55, rim=.7))]


def make_sheet(char):
    cfg = CFG[char]
    p = f'{char}F_'
    fn = (lambda v: FIGS[char](v)) if char != 'dt' else (lambda v: death_fig(v))
    defs, _, top, bot = fn('front')
    W, H = 1500, 1560
    height = bot - top
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
             f'font-family="Trebuchet MS, Verdana, DejaVu Sans, sans-serif">',
             f'<defs>{defs}'
             '<linearGradient id="@bgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7efe4"/>'
             '<stop offset="1" stop-color="#eadccb"/></linearGradient>'
             '<linearGradient id="@night" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101a3a"/>'
             '<stop offset="1" stop-color="#1c2a52"/></linearGradient>'
             '<linearGradient id="@cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff4c9" stop-opacity=".85"/>'
             '<stop offset="1" stop-color="#fff4c9" stop-opacity=".08"/></linearGradient></defs>',
             f'<rect width="{W}" height="{H}" fill="url(#@bgg)"/>',
             f'<text x="30" y="48" font-size="28" font-weight="700" fill="{INK}">{cfg["name"]}  ·  {esc(cfg["opt"])}  ·  FINAL DRAFT</text>',
             f'<text x="30" y="76" font-size="15" fill="#5a4658">{esc(cfg["pitch"])}</text>']
    # row A: three views
    views = [('front', 'FRONT'), ('tq', '3/4'), ('side', 'SIDE')]
    for i, (v, label) in enumerate(views):
        x = 30 + i * 490
        parts.append(panel(x, 96, 460, 600, label))
        _, g, t, b = fn(v)
        sc = min(500 / height, 1.4)
        fx = x + (460 - 400 * sc) / 2
        fy = 96 + 560 - b * sc
        parts.append(f'<ellipse cx="{x+230}" cy="{96+562}" rx="{150*sc:.0f}" ry="10" fill="#000" opacity=".12"/>')
        parts.append(f'<g transform="translate({fx:.1f},{fy:.1f}) scale({sc:.3f})">{uniq(g, v)}</g>')
    # row B: expressions / states
    parts.append(panel(30, 716, 1440, 290, 'EXPRESSIONS' if char != 'dt' else 'STATES (the face never changes, so the hood and the glow do the acting)'))
    if char != 'dt':
        n = len(cfg['exprs'])
        for i, (ex, label) in enumerate(cfg['exprs']):
            x = 50 + i * (1400 / n)
            parts.append(head_tile(char, ex, x + 10, 746, 190, 220))
            parts.append(f'<text x="{x+105}" y="994" font-size="14" text-anchor="middle" fill="{INK}">{esc(label)}</text>')
    else:
        for i, (label, kw) in enumerate(DEATH_STATES):
            x = 50 + i * 280
            _, g, t, b = death_fig('front', **kw)
            parts.append(f'<svg x="{x}" y="740" width="260" height="236" viewBox="0 -230 400 340">{uniq(g, "s"+str(i))}</svg>')
            parts.append(f'<text x="{x+130}" y="994" font-size="14" text-anchor="middle" fill="{INK}">{label}</text>')
    # row C: palette | phone test | transformation or station
    parts.append(panel(30, 1026, 560, 200, 'PALETTE'))
    n = len(cfg['palette'])
    for i, (nm, col) in enumerate(cfg['palette']):
        x = 48 + i * (528 / n)
        parts.append(f'<rect x="{x}" y="1066" width="{528/n-14:.0f}" height="66" rx="12" fill="{col}" stroke="{INK}" stroke-width="2.5"/>')
        parts.append(f'<text x="{x+(528/n-14)/2:.0f}" y="1152" font-size="13" text-anchor="middle" fill="{INK}">{nm}</text>')
        parts.append(f'<text x="{x+(528/n-14)/2:.0f}" y="1170" font-size="11" text-anchor="middle" fill="#7a6577">{col}</text>')
    parts.append(panel(610, 1026, 380, 200, 'SIZE TEST AT PHONE WIDTH'))
    _, g, t, b = fn('front')
    for cxm, h in ((680, 70), (780, 110), (900, 150)):
        sc = h / height
        parts.append(f'<g transform="translate({cxm-200*sc:.1f},{1210-b*sc:.1f}) scale({sc:.3f})">{uniq(g, f"ph{h}")}</g>')
    parts.append('<text x="626" y="1218" font-size="11" fill="#7a6577">70 · 110 · 150 px tall</text>')
    parts.append(panel(1010, 1026, 460, 200, 'TRANSFORMATION: living, then ghost' if char == 'jt'
                       else ('SERVICE STATION, NIGHT' if char == 'dt' else 'WITH JAY-TEE, SAME SCALE')))
    if char == 'jt':
        c = bc.JT_COLORS
        _, gl, _, _ = jt_fig('front', 'smile')
        parts.append(f'<svg x="1022" y="1056" width="190" height="160" viewBox="10 -80 380 440">{uniq(gl, "tl")}</svg>')
        parts.append('<path d="M1226 1126 L1262 1126 M1252 1116 L1264 1126 L1252 1136" stroke="#2b1d2f" stroke-width="4" '
                     'fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<svg x="1272" y="1056" width="190" height="160" viewBox="10 -80 380 440">{ghost_head()}</svg>')
    elif char == 'dt':
        sc = 140 / height
        parts.append('<svg x="1030" y="1062" width="420" height="156" viewBox="0 0 440 176">'
                     '<rect width="440" height="176" rx="12" fill="url(#@night)"/>'
                     '<rect x="0" y="0" width="440" height="20" fill="#d8dde8"/><rect x="20" y="18" width="400" height="6" fill="#fff8d6"/>'
                     '<polygon points="30,24 410,24 430,160 10,160" fill="url(#@cone)"/>'
                     '<rect x="0" y="154" width="440" height="22" fill="#161c30"/>'
                     '<rect x="26" y="78" width="30" height="78" rx="4" fill="#394468"/><rect x="32" y="88" width="18" height="20" fill="#8fd0ff" opacity=".7"/>'
                     f'<ellipse cx="300" cy="156" rx="50" ry="6" fill="#000" opacity=".35"/>'
                     f'<g transform="translate({300-200*sc:.1f},{158-b*sc:.1f}) scale({sc:.3f})">{uniq(g, "st")}</g></svg>')
    else:
        # Rachel next to Jay-Tee at the same scale
        dj, gj, _, bj = jt_fig('front')
        sc = 150 / height
        parts.append(f'<g transform="translate({1100-200*sc:.1f},{1210-b*sc:.1f}) scale({sc:.3f})">{uniq(g, "pr")}</g>')
        parts.append(f'<g transform="translate({1260-200*sc:.1f},{1210-bj*sc:.1f}) scale({sc:.3f})">{uniq(JT_ALIAS(gj), "pj")}</g>')
    # row D: notes + honesty
    parts.append(panel(30, 1246, 1440, 290, 'NOTES'))
    y = 1298
    for nt in cfg['notes']:
        for li, ln in enumerate(wrap(nt, 150)):
            parts.append(f'<text x="{52 if li==0 else 68}" y="{y}" font-size="15" fill="{INK}">{"•  " if li==0 else ""}{esc(ln)}</text>')
            y += 22
        y += 8
    parts.append('<text x="52" y="1480" font-size="12" fill="#7a6577">Code-drawn final draft: flat vector, soft gradients, grain overlay. It is flatter than the painted art, and this is not approved until you say so.</text>')
    parts.append('<text x="52" y="1498" font-size="12" fill="#7a6577">A painted version needs an image generator with the standing Ghost Boy (refs/) as the style reference.</text>')
    parts.append('<text x="52" y="1516" font-size="12" fill="#7a6577">Layered file for animation: characters/final/ (head, eyes, mouth, hair, hood, torso, arms, legs, shoes).</text>')
    parts.append(f'<rect width="{W}" height="{H}" filter="url(#@grain)" opacity=".5" pointer-events="none"/>')
    parts.append('</svg>')
    svg = '\n'.join(parts)
    if char == 'rc':  # Jay-Tee beside Rachel needs his own gradients
        svg = svg.replace('</defs>', bc.jt_defs(bc.JT_COLORS).replace('id="@', 'id="@J') + '</defs>', 1)
    return svg.replace('@', p)


def JT_ALIAS(g):
    """Jay-Tee's figure inside Rachel's sheet needs its own gradient prefix: copy defs separately."""
    return g.replace('url(#@', 'url(#@J')


JT_EXTRA_DEFS = None


def ghost_head():
    """Living head's ghost twin: white skin, big eyes, hood up, no brows or nose (as in the locked design)."""
    cg = dict(bc.JT_COLORS, skin='#efe8f8', skin_hi='#ffffff', skin_shade='#cdbfe6', hair='#efe8f8', hair_hi='#ffffff')
    e = dict(frx=104, fry=110, edx=48, erx=18, ery=25, brow=False, nose=False, ears=False)
    g = bc.hood_up(cg) + bc.neck(cg) + face_ex(cg, e, 'smile') + bc.curl('url(#@gskin)')
    defs = rg('gskin', cg['skin_hi'], cg['skin'], cg['skin_shade']) + lg('hood', cg['hood_hi'], cg['hood'])
    g = g.replace('url(#@skin)', 'url(#@gskin)').replace('url(#@hood)', 'url(#@ghood)')
    defs = defs.replace('id="@hood"', 'id="@ghood"')
    return f'<defs>{defs}</defs><g id="ghost-head">{bc.bighead(g)}</g>'


# ---------- layered animation files ----------
def layered(char):
    cfg = CFG[char]
    fn = jt_fig if char == 'jt' else rc_fig if char == 'rc' else None
    defs, g, top, bot = (fn('front') if fn else death_fig('front'))
    body = f'<g id="{cfg["name"].lower()}">{g}</g>'
    variants = ''
    if char != 'dt':
        vs = []
        for ex, label in cfg['exprs']:
            _, gv, _, _ = fn('front', ex)
            hd = re.search(r'<g id="head-scale".*', gv, re.S).group(0)
            vs.append(f'<g id="expr-{ex}" display="none">{hd}</g>')
        variants = f'<g id="expression-variants" display="none">{"".join(vs)}</g>'
    else:
        vs = [f'<g id="state-{lbl.replace(" ", "-")}" display="none">{re.search(chr(60)+"g id=.head.>.*", death_fig("front", **kw)[1], re.S).group(0)}</g>'
              for lbl, kw in DEATH_STATES[1:3]]
        variants = f'<g id="state-variants" display="none">{"".join(vs)}</g>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {top-10} 400 {bot-top+30}" '
           f'width="400" height="{bot-top+30}"><title>{cfg["name"]} layered (final draft)</title>'
           f'<defs>{defs}</defs>{body}{variants}</svg>')
    return svg.replace('@', '')


def lineup():
    figs = []
    for char, label, sub in (('jt', 'JAY-TEE', 'Option B'), ('rc', 'RACHEL', 'Option A'), ('dt', 'DEATH', 'Option A')):
        if char == 'dt':
            defs, g, _, _ = death_fig('front')
        else:
            defs, g, _, _ = FIGS[char]('front')
        p = f'{char}L_'
        svg = f'<svg viewBox="0 -215 400 880" height="430" xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{uniq(g, char)}</svg>'
        figs.append(f'<figure><div class="fig">{svg.replace("@", p)}</div><figcaption><b>{label}</b><br>'
                    f'<span>{sub}, final draft</span></figcaption></figure>')
    return f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ghost Boy: character lineup (final drafts)</title>
<style>
body{{margin:0;background:#2b2433;color:#f4ece4;font-family:Trebuchet MS,Verdana,DejaVu Sans,sans-serif}}
header{{padding:24px 32px}} h1{{margin:0 0 6px;font-size:26px}} p{{margin:4px 0;color:#cdbfd0;max-width:900px;line-height:1.45}}
.strip{{display:flex;gap:22px;align-items:flex-end;overflow-x:auto;padding:24px 32px 36px;background:linear-gradient(#3a3046,#2b2433)}}
figure{{margin:0;flex:0 0 auto;text-align:center}} .fig{{background:radial-gradient(ellipse at 50% 85%,#4a3d5c,#31283d 70%);border-radius:18px;padding:8px 10px 0}}
figcaption{{margin-top:8px;font-size:13px;line-height:1.35;color:#e8dcea}} figcaption span{{color:#b9a9bd}}
.ref img{{height:400px;border-radius:14px;background:#fff}}
footer{{padding:18px 32px 40px;color:#b9a9bd;font-size:13px;max-width:900px;line-height:1.5}}
</style></head><body>
<header><h1>Ghost Boy, Jay-Tee, Rachel, Death</h1>
<p>Same scale for all four, so proportions can be checked. Jay-Tee and Rachel share Ghost Boy's chibi proportions; Death is taller on purpose.</p>
<p><b>Final drafts, awaiting your approval.</b> Ghost Boy is the painted locked design; the other three are code-drawn, so they look flatter.</p></header>
<div class="strip">
<figure class="ref"><img src="refs/1-standing-full-body-LOCKED.jpg" alt="Ghost Boy locked design"><figcaption><b>GHOST BOY</b><br><span>locked reference</span></figcaption></figure>
{''.join(figs)}
</div>
<footer>Full sheets are in sheets/. Layered animation files are in characters/final/. The previous option lineup is lineup-options.html.</footer>
</body></html>'''


def main():
    os.makedirs(SHEETS, exist_ok=True)
    os.makedirs(FINAL, exist_ok=True)
    for char in ('jt', 'rc', 'dt'):
        with open(os.path.join(SHEETS, CFG[char]['file']), 'w') as f:
            f.write(make_sheet(char))
        name = CFG[char]['name'].lower().replace(' ', '-')
        name = {'jt': 'jay-tee', 'rc': 'rachel', 'dt': 'death'}[char]
        with open(os.path.join(FINAL, f'{name}-layered.svg'), 'w') as f:
            f.write(layered(char))
        print('wrote', char)
    with open(os.path.join(ROOT, 'lineup.html'), 'w') as f:
        f.write(lineup())
    print('wrote lineup.html')


if __name__ == '__main__':
    main()
