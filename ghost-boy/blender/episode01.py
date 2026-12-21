"""Ghost Boy origin, Episode 1: "Seat Next to Me" (24 s, 9:16, loops). DRAFT.
Run: python episode01.py [still FRAME | anim]   Output: ../animation/ep01/
"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gb_common import *  # noqa

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'animation', 'ep01')
FPS, SECONDS = 24, 24
NF = FPS * SECONDS
RES = (int(os.environ.get('GB_W', 540)), int(os.environ.get('GB_H', 960)))
SAMPLES = int(os.environ.get('GB_SAMPLES', 12))
D = math.radians

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS
S.frame_start, S.frame_end = 1, NF


def F(sec):
    return int(round(sec * FPS)) + 1


def key(o, prop, sec, val, idx=None):
    if idx is None:
        setattr(o, prop, val)
        o.keyframe_insert(prop, frame=F(sec))
    else:
        v = list(getattr(o, prop))
        v[idx] = val
        setattr(o, prop, tuple(v))
        o.keyframe_insert(prop, index=idx, frame=F(sec))


def keys(o, prop, track):
    """track: list of (sec, value) with vector values"""
    for sec, val in track:
        setattr(o, prop, val)
        o.keyframe_insert(prop, frame=F(sec))


# ---------- room ----------
WOOD = mat('wood', (.55, .33, .18), .5)
WALL = mat('wall', (.95, .82, .62), .9)
DESK = mat('desk', (.78, .55, .32), .5)
METAL = mat('metal', (.25, .25, .28), .4, metal=.8)
WIN = mat('win', (1, .95, .8), 1, emit=(1, .93, .75), emit_str=14)
BOARD = mat('board', (.12, .28, .22), .8)
BAG = mat('bag', (.85, .25, .18), .6)
BAG2 = mat('bag2', (.15, .15, .22), .6)

box('floor', (.5, 1, -.02), (14, 9, .04), WOOD, bevel=0)
box('backwall', (.5, 2.3, 1.6), (14, .1, 3.4), WALL, bevel=0)
box('leftwall', (-3.2, 0, 1.6), (.1, 9, 3.4), WALL, bevel=0)
box('rightwall', (4.8, 0, 1.6), (.1, 9, 3.4), WALL, bevel=0)
box('board', (.5, 2.22, 1.5), (2.8, .03, 1.1), BOARD, bevel=0)
box('boardframe', (.5, 2.235, 1.5), (2.95, .02, 1.25), mat('frame', (.5, .35, .2), .6), bevel=0)
# window (back wall, left) with glow
box('window', (-1.7, 2.22, 1.7), (1.3, .03, 1.5), WIN, bevel=0)
for dx in (-.33, .33):
    box('mullion', (-1.7 + dx, 2.2, 1.7), (.04, .04, 1.5), mat('wf', (.9, .85, .75), .6), bevel=0)
box('mullionH', (-1.7, 2.2, 1.7), (1.3, .04, .04), mat('wf2', (.9, .85, .75), .6), bevel=0)
# long desk + two stools
box('desktop', (.45, -.48, .62), (1.9, .55, .05), DESK)
for x in (-.35, 1.25):
    for y in (-.66, -.3):
        box('desklegs', (x, y, .3), (.04, .04, .6), METAL, bevel=0)
for x in (0.0, .85):
    cyl('stool', (x, 0, .22), .17, .05, DESK, parent=None)
    for dx, dy in ((.1, .1), (-.1, .1), (.1, -.1), (-.1, -.1)):
        cyl('stoolleg', (x + dx, dy, .11), .012, .22, METAL)
# books and pencil on desk
box('book1', (-.1, -.5, .66), (.3, .22, .03), mat('b1', (.2, .35, .6), .6))
box('book2', (-.1, -.5, .69), (.28, .2, .03), mat('b2', (.7, .25, .2), .6), rot=(0, 0, D(8)))
cyl('pencil', (.2, -.46, .655), .008, .18, mat('pn', (.95, .75, .15), .5), rot=(0, D(90), D(20)))
# backpack
bag = empty('bag', (.85, 0, .43))
box('bagbody', (0, 0, 0), (.3, .2, .34), BAG, bag, bevel=.04)
box('bagpocket', (0, -.11, -.03), (.2, .05, .16), BAG2, bag, bevel=.02)
# an extra distant desk row for depth
for x in (-2.2, 2.9):
    box('deskfar', (x, 1.2, .55), (1.0, .5, .05), DESK)
    box('deskfarl', (x, 1.2, .27), (.9, .4, .5), mat('df', (.6, .4, .24), .6), bevel=0)

# ---------- characters ----------
JT = kid('JayTee', dict(skin=(.30, .16, .09), hair=(.03, .02, .03), hair_kind='curly', hood=(.78, .15, .2),
                        jacket=(.05, .09, .26), sleeve=(.92, .92, .94), top=(.78, .12, .16), bottom=(.07, .07, .09),
                        shoe=(.95, .95, .95), cuff=(.78, .12, .16), number=True, long_legs=True))
RC = kid('Rachel', dict(skin=(.42, .24, .14), hair=(.07, .04, .05), hair_kind='bun', hood=None,
                        jacket=(.93, .86, .72), top=(.93, .86, .72), bottom=(.2, .3, .55),
                        shoe=(.95, .93, .9), scarf=(.98, .72, .08)))
# the 21 hoodie needs shorts on Jay-Tee: legs skin shows below black shorts
for r in (JT, RC):
    r['root'].rotation_euler = (0, 0, D(-90))   # facing -Y (toward camera)

SIT_Z = -.06


def sit_pose(r, sec0, sec1):
    for h in ('hipL', 'hipR'):
        r[h].rotation_euler = (0, 0, 0)
        r[h].keyframe_insert('rotation_euler', frame=F(sec0))
        r[h].rotation_euler = (0, D(-85), 0)
        r[h].keyframe_insert('rotation_euler', frame=F(sec1))


# --- Jay-Tee: seated the whole time
JT['root'].location = (0, 0, SIT_Z)
for h in ('hipL', 'hipR'):
    JT[h].rotation_euler = (0, D(-85), 0)
    JT[h].keyframe_insert('rotation_euler', frame=1)
# arms resting in lap
for s_ in ('shL', 'shR'):
    JT[s_].rotation_euler = (0, D(-35), 0)
    JT[s_].keyframe_insert('rotation_euler', frame=1)
keys(JT['root'], 'location', [(0, (0, 0, SIT_Z)), (24, (0, 0, SIT_Z))])


def head_track(r, track):
    """track entries: (sec, yaw, pitch, roll) in degrees"""
    for sec, yaw, pit, roll in track:
        r['head'].rotation_euler = (D(roll), D(pit), D(yaw))
        r['head'].keyframe_insert('rotation_euler', frame=F(sec))


def eyes_track(r, track):
    """(sec, dy, dz) eye shift within the head"""
    for sec, dy, dz in track:
        for e in r['eyes']:
            e.location = (0, dy, dz)
            e.keyframe_insert('location', frame=F(sec))


def blink(r, secs):
    for s in secs:
        for e in r['eyes']:
            for t, v in ((s - .08, 1), (s, .08), (s + .1, 1)):
                e.scale = (1, 1, v)
                e.keyframe_insert('scale', frame=F(t))


# Jay-Tee head/eyes: calm, glances toward the door at 3.4 s, then toward Rachel, then down (shy), then back
head_track(JT, [(0, 0, 0, 0), (3.2, 0, 0, 0), (3.9, 28, 2, 0), (5.8, 28, 2, 0), (8.5, 14, -3, 0), (10.5, 26, 0, 0),
                (12.2, 26, 0, 0), (13.4, 8, 20, 0), (18.5, 8, 20, 0), (19.6, 18, 8, 0), (21.0, 0, 6, 0),
                (22.5, 0, 0, 0), (24, 0, 0, 0)])
eyes_track(JT, [(0, 0, 0), (3.2, 0, 0), (3.9, .014, 0), (10.5, .014, 0), (13.4, -.008, -.02), (18.5, -.008, -.02),
                (19.6, .01, 0), (22.5, 0, 0), (24, 0, 0)])
blink(JT, [2.2, 7.0, 11.8, 16.0, 21.2])
# Jay-Tee reaches for the bag at the end (puts it back on the stool): right arm forward
for s_, track in (('shL', [(0, -35), (20.6, -35), (21.4, -100), (22.2, -100), (22.9, -35), (24, -35)]),):
    for sec, a in track:
        JT[s_].rotation_euler = (0, D(a), 0)
        JT[s_].keyframe_insert('rotation_euler', frame=F(sec))

# ---------- Rachel ----------
STEP = 1.0
W0, W1 = 2.4, 6.0     # walk in along y=.95 from x=4.6 to x=.85
spd_x = (4.6 - .85) / (W1 - W0)


def walk_cycle(r, a, b, amp=28):
    for f in range(F(a), F(b) + 1):
        t = (f - 1) / FPS
        ph = 2 * math.pi * (t - a) / STEP
        sw = D(amp) * math.sin(ph)
        r['hipL'].rotation_euler = (0, -sw, 0)
        r['hipR'].rotation_euler = (0, sw, 0)
        r['hipL'].keyframe_insert('rotation_euler', frame=f)
        r['hipR'].keyframe_insert('rotation_euler', frame=f)
        r['shL'].rotation_euler = (0, D(18) * math.sin(ph), 0)
        r['shR'].rotation_euler = (0, -D(18) * math.sin(ph), 0)
        r['shL'].keyframe_insert('rotation_euler', frame=f)
        r['shR'].keyframe_insert('rotation_euler', frame=f)
        r['bob'].location = (0, 0, .02 * abs(math.sin(ph)) - .008)
        r['bob'].keyframe_insert('location', frame=f)


def stand(r, sec):
    for h in ('hipL', 'hipR'):
        r[h].rotation_euler = (0, 0, 0)
        r[h].keyframe_insert('rotation_euler', frame=F(sec))
    for s_ in ('shL', 'shR'):
        r[s_].rotation_euler = (0, 0, 0)
        r[s_].keyframe_insert('rotation_euler', frame=F(sec))
    r['bob'].location = (0, 0, 0)
    r['bob'].keyframe_insert('location', frame=F(sec))


R = RC['root']
# placement keys: (sec, (x, y, z), yaw)
place = [(0, (6, .95, 0), 180), (W0, (4.6, .95, 0), 180), (W1, (.85, .95, 0), 180),
         (6.0, (.85, .95, 0), 180), (6.7, (.85, .95, 0), 270),  # turn to face the camera
         (7.5, (.85, .38, 0), 270),                               # step up to the stool
         (8.9, (.85, .38, 0), 270),
         (9.7, (.85, 0, SIT_Z + .02), 270), (10.0, (.85, 0, SIT_Z), 270),   # sit
         (19.4, (.85, 0, SIT_Z), 270), (19.9, (.85, .12, 0), 270), (20.6, (.85, .5, 0), 270),
         (21.3, (.85, .95, 0), 270), (21.8, (.85, .95, 0), 360), (22.2, (.85, .95, 0), 360),
         (24, (6.2, .95, 0), 360)]
for sec, loc, yaw in place:
    R.location = loc
    R.rotation_euler = (0, 0, D(yaw))
    R.keyframe_insert('location', frame=F(sec))
    R.keyframe_insert('rotation_euler', frame=F(sec))
stand(RC, 0)
walk_cycle(RC, W0, W1)
stand(RC, 6.4)
walk_cycle(RC, 6.9, 7.5, amp=20)
stand(RC, 7.6)
# sit down (hips forward) 9.2 to 10.0; stand 19.4 to 19.9
for h in ('hipL', 'hipR'):
    for sec, a in ((8.9, 0), (10.0, -85), (19.4, -85), (19.9, 0)):
        RC[h].rotation_euler = (0, D(a), 0)
        RC[h].keyframe_insert('rotation_euler', frame=F(sec))
walk_cycle(RC, 20.0, 21.3, amp=24)
stand(RC, 21.5)
walk_cycle(RC, 22.2, 24, amp=28)
# arms: lift bag at 7.5-8.5, rest in lap while seated
for s_ in ('shL', 'shR'):
    for sec, a in ((7.5, 0), (7.9, -95), (8.5, -95), (9.1, -20), (10.0, -35), (19.4, -35), (19.9, 0)):
        RC[s_].rotation_euler = (0, D(a), 0)
        RC[s_].keyframe_insert('rotation_euler', frame=F(sec))
# bag: on stool -> lifted -> desk -> (Jay-Tee puts it back at 21 to 22.9)
for sec, loc in ((0, (.85, 0, .43)), (7.6, (.85, 0, .43)), (8.0, (.85, -.05, .72)), (8.5, (.2, -.3, .8)),
                 (9.1, (-.3, -.45, .72)), (20.6, (-.3, -.45, .72)), (21.4, (-.1, -.3, .85)), (22.2, (.6, -.1, .6)),
                 (22.9, (.85, 0, .43)), (24, (.85, 0, .43))):
    bag.location = loc
    bag.keyframe_insert('location', frame=F(sec))
# Rachel head: friendly, looks at the bag, then at Jay-Tee, teasing tilt, laughs, bell
head_track(RC, [(0, 0, 0, 0), (7.0, 0, 8, 0), (8.6, 0, 8, 0), (10.2, -20, 0, 0), (12.0, -20, 0, 0),
                (12.8, -26, -3, -12), (15.6, -26, -3, -12), (16.2, -22, 0, -4), (19.0, -22, 0, 0),
                (19.8, 0, 0, 0), (24, 0, 0, 0)])
blink(RC, [3.0, 9.4, 14.5, 18.0])
# laugh: smile off, mouth open between 13.5 and 15.4, teasing brow at 12.5
sm = RC['smile']
for sec, s in ((0, 1), (13.3, 1), (13.4, .001), (15.4, .001), (15.5, 1), (24, 1)):
    sm.scale = (s, s, s)
    sm.keyframe_insert('scale', frame=F(sec))
mo = RC['mouth_open']
for sec, s in ((0, .0), (13.3, .0), (13.6, 1), (14.4, .55), (15.0, 1), (15.4, 0), (24, 0)):
    mo.scale = (.012, .035 * (.6 + .4 * s), .001 + .04 * s)
    mo.keyframe_insert('scale', frame=F(sec))
b0 = RC['brows'][0]
for sec, z in ((0, .13), (12.2, .13), (12.7, .155), (15.8, .155), (16.4, .13), (24, .13)):
    b0.location = (.28, b0.location.y, z)
    b0.keyframe_insert('location', frame=F(sec))
# Jay-Tee small smile grows at 14 s (bashful)
jm = JT['smile']
for sec, s in ((0, .8), (13.5, .8), (15.0, 1.25), (18.5, 1.25), (20, .8), (24, .8)):
    jm.scale = (s, s, s)
    jm.keyframe_insert('scale', frame=F(sec))

# ---------- lights + sky ----------
w = bpy.data.worlds.new('w')
S.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (1, .86, .65, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = .55
bpy.ops.object.light_add(type='SUN', location=(-2, 6, 5), rotation=(D(120), 0, D(-200)))
sun = bpy.context.active_object
sun.data.energy, sun.data.color, sun.data.angle = 3.0, (1, .78, .5), D(3)
bpy.ops.object.light_add(type='AREA', location=(-1.5, -3.0, 2.8))
fill = bpy.context.active_object
fill.data.energy, fill.data.size, fill.data.color = 150, 3.5, (1, .88, .78)
fill.rotation_euler = (D(65), 0, D(-14))
bpy.ops.object.light_add(type='AREA', location=(2.8, -2.0, 1.7))
rim = bpy.context.active_object
rim.data.energy, rim.data.size, rim.data.color = 90, 2.0, (1, .75, .6)
rim.rotation_euler = (D(78), 0, D(40))

# ---------- camera ----------
cd = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cd)
S.collection.objects.link(cam)
S.camera = cam
tgt = empty('tgt')
cd.sensor_fit = 'VERTICAL'
cd.sensor_height = 36
cd.dof.use_dof = True
cd.dof.focus_object = tgt
tc = cam.constraints.new('TRACK_TO')
tc.target, tc.track_axis, tc.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
cd.dof.aperture_fstop = 4.0
A_POS, A_TGT, A_LENS = (.45, -3.5, 1.35), (.42, 0, .98), 30
SH = [  # sec, cam pos, target, lens
    (0, A_POS, A_TGT, A_LENS), (6.0, (.5, -3.2, 1.3), (.45, 0, .98), 30),
    (6.01, (.62, -2.9, 1.2), (.55, 0, .92), 30), (12.0, (.6, -2.6, 1.2), (.5, 0, .95), 32),
    (12.01, (.45, -2.7, 1.15), (.43, 0, 1.0), 33), (19.0, (.45, -2.45, 1.15), (.43, 0, 1.0), 33),
    (24, A_POS, A_TGT, A_LENS)]
for sec, p, t, l in SH:
    cam.location = p
    cam.keyframe_insert('location', frame=F(sec))
    tgt.location = t
    tgt.keyframe_insert('location', frame=F(sec))
    cd.lens = l
    cd.keyframe_insert('lens', frame=F(sec))
# hard cuts at 6.0 -> 6.01 and 12.0 -> 12.01
def fcs(idb):
    act = idb.animation_data.action
    return [fc for lyr in act.layers for st in lyr.strips for cb in st.channelbags for fc in cb.fcurves]


for idb in (cam, tgt, cd):
    if idb.animation_data:
        for fc in fcs(idb):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR'
# ---------- render ----------
S.render.engine = 'CYCLES'
S.cycles.device = 'CPU'
S.cycles.samples = SAMPLES
S.cycles.use_denoising = True
S.cycles.max_bounces = 5
S.render.resolution_x, S.render.resolution_y = RES
S.render.resolution_percentage = 100
S.view_settings.view_transform = 'AgX'
S.view_settings.exposure = -.5
S.render.image_settings.file_format = 'PNG'


def main():
    os.makedirs(OUT, exist_ok=True)
    mode = sys.argv[-2] if len(sys.argv) > 2 and sys.argv[-2] == 'still' else (sys.argv[-1] if sys.argv[-1] == 'anim' else None)
    if mode == 'still':
        f = int(sys.argv[-1])
        S.frame_set(f)
        S.render.filepath = os.path.join(OUT, f'still_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
    elif mode == 'anim':
        S.render.filepath = os.path.join(OUT, 'f_')
        S.frame_step = 2
        S.render.use_overwrite = False
        S.render.use_placeholder = True
        bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'ep01.blend'))


main()
