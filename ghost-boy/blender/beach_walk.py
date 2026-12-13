"""Ghost Boy: 30 s beach walk, built entirely in Blender Python (bpy).

Run headless:   python beach_walk.py [still FRAME | anim]      (needs `pip install bpy`)
Or in Blender:  Scripting tab > open this file > Run Script    (builds the scene, then you can render)
Output: ../animation/render/*.png , ../blender/ghost_boy_beach_walk.blend
Look: soft Pixar-style 3D (subsurface skin, warm sunset key, rim light, depth of field). Character is an
interpretation of the locked 2D design, not a copy of it.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
OUTDIR = os.path.join(HERE, '..', 'animation', 'render')
FPS, SECONDS = 24, 30
NF = FPS * SECONDS
RES = (int(os.environ.get('GB_W', 540)), int(os.environ.get('GB_H', 960)))
SAMPLES = int(os.environ.get('GB_SAMPLES', 24))
SPEED = 0.85   # metres per second
STEP = 1.0     # seconds per full walk cycle (two steps)

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.fps = FPS
S.frame_start, S.frame_end = 1, NF


# ---------- helpers ----------
def mat(name, col, rough=.5, sss=0.0, emit=None, emit_str=0.0, spec=.5, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, .45, .3)
        b.inputs['Subsurface Scale'].default_value = .05
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = emit_str
    if coat:
        b.inputs['Coat Weight'].default_value = coat
    return m


def smooth(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def sphere(name, loc, sc, m, parent=None, seg=40):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc)
    o = bpy.context.active_object
    o.name, o.scale = name, sc
    o.data.materials.append(m)
    smooth(o)
    if parent:
        o.parent = parent
    return o


def cyl(name, loc, r, d, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    smooth(o)
    if parent:
        o.parent = parent
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    S.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def curve(name, pts, bevel, m, parent=None, loc=(0, 0, 0), cyclic=False):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = bevel
    c.bevel_resolution = 6
    sp = c.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (*v, 1)
    o = bpy.data.objects.new(name, c)
    S.collection.objects.link(o)
    o.location = loc
    c.materials.append(m)
    if parent:
        o.parent = parent
    return o


# ---------- materials ----------
SKIN = mat('skin', (.98, .93, .90), .42, sss=.35, coat=.12)
BLUSH = mat('blush', (.95, .55, .55), .6)
EYE = mat('eye', (.01, .008, .015), .3, coat=.35)
GLINT = mat('glint', (1, 1, 1), .2, emit=(1, 1, 1), emit_str=6)
LILAC = mat('lilac', (.78, .7, 1), .2, emit=(.78, .7, 1), emit_str=4)
HOOD = mat('hood', (.7, .12, .06), .7)
JACKET = mat('jacket', (.06, .32, .30), .65)
HOODIE = mat('hoodie', (.85, .22, .12), .75)
NUM = mat('num', (.98, .9, .75), .8)
JEANS = mat('jeans', (.12, .14, .22), .8)
SHOE = mat('shoe', (.42, .25, .12), .6)
PHONE = mat('phones', (.16, .09, .05), .35, coat=.3)
CORD = mat('cord', (.12, .07, .04), .5)
SAND = mat('sand', (.95, .5, .2), .95, sss=.1)
WET = mat('wet', (.55, .28, .14), .35)

# ---------- character ----------
root = empty('GhostBoy', (0, 0, 0))
bob = empty('bob', (0, 0, 0), root)
HIP_Z, SH_Z = .34, .62

# legs: pivot at hip, swing about Y
legs, shoes_ = {}, {}
for side, y in (('L', .1), ('R', -.1)):
    piv = empty(f'hip{side}', (0, y, HIP_Z), bob)
    sphere(f'leg{side}', (0, 0, -.14), (.085, .085, .18), JEANS, piv)
    sphere(f'shoe{side}', (.045, 0, -.30), (.13, .085, .06), SHOE, piv)
    legs[side] = piv
torso = empty('torso', (0, 0, 0), bob)
sphere('jacket', (0, 0, .5), (.19, .18, .22), JACKET, torso)
sphere('hoodie', (.07, 0, .47), (.15, .14, .17), HOODIE, torso)
# collar rim
sphere('collar', (0, 0, .69), (.18, .17, .05), HOOD, torso)
txt = bpy.data.curves.new('num', 'FONT')
txt.body, txt.size, txt.extrude, txt.align_x, txt.align_y = '21', .1, .004, 'CENTER', 'CENTER'
tn = bpy.data.objects.new('num21', txt)
S.collection.objects.link(tn)
tn.location, tn.rotation_euler = (.216, 0, .46), (math.radians(90), 0, math.radians(90))
tn.parent = torso
txt.materials.append(NUM)
# arms
arms = {}
for side, y in (('L', .22), ('R', -.22)):
    piv = empty(f'shoulder{side}', (0, y, SH_Z), bob)
    sphere(f'arm{side}', (0, 0, -.13), (.075, .075, .17), JACKET, piv)
    sphere(f'hand{side}', (0, 0, -.30), (.065, .065, .065), SKIN, piv)
    arms[side] = piv
# head
head = empty('head', (0, 0, .95), bob)
sphere('face', (0, 0, 0), (.30, .29, .28), SKIN, head, seg=64)
for s_ in (1, -1):
    sphere('eye', (.268, s_ * .115, .02), (.03, .045, .07), EYE, head)
    sphere('glint', (.292, s_ * .106, .06), (.012, .012, .014), GLINT, head, seg=16)
    sphere('glintL', (.288, s_ * .124, -.02), (.008, .008, .008), LILAC, head, seg=12)
    sphere('cheek', (.25, s_ * .19, -.07), (.02, .05, .035), BLUSH, head)
smile = [(.285, .06 * math.sin(t), -.075 - .018 * math.cos(t) * 0 + .028 * (1 - math.cos(t * 1.0)) * .0 - .03 * (1 - (t / .9) ** 2) * -1)
         for t in [i * .9 / 8 - .45 for i in range(9)]]
smile = [(.286, yy, -.085 + .03 * (yy / .06) ** 2) for yy in [(-.06 + .015 * i) for i in range(9)]]
curve('smile', smile, .0065, mat('smile', (.1, .05, .06), .5), head)
# the curl (whipped soft shape on top)
sphere('curl_a', (.06, -.02, .27), (.14, .1, .075), SKIN, head)
sphere('curl_b', (.15, .03, .245), (.07, .06, .055), SKIN, head)
# hood: a slightly smaller sphere around the head, so the face pokes out of the front opening
hood = sphere('hood', (-.13, 0, -.01), (.34, .35, .35), HOOD, head, seg=56)
# headphones: band over the head, cups at the ears
band = [(-.02, .325 * math.cos(a), .325 * math.sin(a) + .0) for a in [math.radians(d) for d in range(0, 181, 12)]]
curve('band', band, .022, PHONE, head)
for s_ in (1, -1):
    cup = cyl('cup', (-.02, s_ * .335, .0), .115, .075, PHONE, rot=(math.radians(90), 0, 0), parent=head)
    cyl('cupring', (-.02, s_ * .375, .0), .08, .02, mat('ring', (.3, .17, .09), .4), rot=(math.radians(90), 0, 0), parent=head)
cord_a = curve('cordA', [(-.02, -.33, -.06), (-.02, -.36, -.2), (.0, -.3, -.34), (.05, -.2, -.38)], .011, CORD, head)
cord_b = curve('cordB', [(.05, -.2, .66), (.12, -.26, .5), (.16, -.25, .44), (.15, -.2, .4)], .011, CORD, torso)
# pocket hand: right arm bent into the jacket pocket
arms['R'].rotation_euler = (0, math.radians(-28), 0)


# ---------- animation ----------
def key(o, prop, f, interp='BEZIER'):
    o.keyframe_insert(prop, frame=f)
    if o.animation_data and o.animation_data.action:
        pass


def clip(o, data_path):
    pass


for f in range(1, NF + 1, 1):
    t = (f - 1) / FPS
    ph = 2 * math.pi * t / STEP
    S.frame_set(f)
    root.location = (SPEED * t, 0, 0)
    root.keyframe_insert('location', frame=f)
    swing = math.radians(30) * math.sin(ph)
    for side, sgn in (('L', 1), ('R', -1)):
        legs[side].rotation_euler = (0, -swing * sgn, 0)
        legs[side].keyframe_insert('rotation_euler', frame=f)
    arms['L'].rotation_euler = (0, math.radians(26) * math.sin(ph), 0)
    arms['L'].keyframe_insert('rotation_euler', frame=f)
    bob.location = (0, 0, .022 * abs(math.sin(ph)) - .008)
    bob.keyframe_insert('location', frame=f)
    beat = 2 * math.pi * t * 1.5
    head.rotation_euler = (math.radians(2.5) * math.sin(beat * .5), math.radians(4) * math.sin(beat) , math.radians(5) * math.sin(beat * .5))
    head.keyframe_insert('rotation_euler', frame=f)
    hood.rotation_euler = (0, math.radians(2) * math.sin(ph - .6), 0)
    hood.keyframe_insert('rotation_euler', frame=f)
    torso.rotation_euler = (0, 0, math.radians(3) * math.sin(ph))
    torso.keyframe_insert('rotation_euler', frame=f)

# ---------- environment ----------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -6, 0))
sand = bpy.context.active_object
sand.name, sand.scale = 'sand', (140, 20, 1)
sand.location = (30, -6.5, 0)
sand.data.materials.append(SAND)
sub = sand.modifiers.new('sub', 'SUBSURF')
sub.subdivision_type = 'SIMPLE'
sub.levels = sub.render_levels = 6
tex = bpy.data.textures.new('ripples', 'CLOUDS')
tex.noise_scale = 1.6
dis = sand.modifiers.new('disp', 'DISPLACE')
dis.texture, dis.strength, dis.mid_level = tex, .06, .5
smooth(sand)
bpy.ops.mesh.primitive_plane_add(size=1, location=(30, 3.0, -.003))
wetp = bpy.context.active_object
wetp.name, wetp.scale = 'wetsand', (140, 1.2, 1)
wetp.data.materials.append(WET)
bpy.ops.mesh.primitive_plane_add(size=1, location=(30, 60, -.06))
sea = bpy.context.active_object
sea.name, sea.scale = 'sea', (400, 120, 1)
seam = mat('sea', (.16, .2, .36), .08)
seam.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = .7
sea.data.materials.append(seam)
sub2 = sea.modifiers.new('sub', 'SUBSURF')
sub2.subdivision_type = 'SIMPLE'
sub2.levels = sub2.render_levels = 7
wv = sea.modifiers.new('wave', 'WAVE')
wv.height, wv.width, wv.narrowness, wv.speed = .09, 1.6, 4.0, 0.0
wv.start_position_y = -30
wv.use_x = False
wv.time_offset = 0
wv.keyframe_insert('time_offset', frame=1)
wv.time_offset = -40
wv.keyframe_insert('time_offset', frame=NF)
# foam strip at the waterline
bpy.ops.mesh.primitive_plane_add(size=1, location=(30, 3.5, .004))
foam = bpy.context.active_object
foam.name, foam.scale = 'foam', (140, 1.0, 1)
fm = bpy.data.materials.new('foam')
fm.use_nodes = True
nt = fm.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
out = nt.nodes.new('ShaderNodeOutputMaterial')
mixs = nt.nodes.new('ShaderNodeMixShader')
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
em = nt.nodes.new('ShaderNodeBsdfDiffuse')
em.inputs['Color'].default_value = (1, .93, .85, 1)
tc = nt.nodes.new('ShaderNodeTexCoord')
nz = nt.nodes.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 5
mp = nt.nodes.new('ShaderNodeMapping')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
ramp = nt.nodes.new('ShaderNodeValToRGB')
gr = nt.nodes.new('ShaderNodeMath')
gr.operation = 'MULTIPLY'
ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .55, .66
mp.inputs['Scale'].default_value = (1, 1, 1)
nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
nt.links.new(sep.outputs['Y'], gr.inputs[0]) if False else None
nt.links.new(ramp.outputs['Color'], mixs.inputs['Fac'])
nt.links.new(tr.outputs[0], mixs.inputs[1])
nt.links.new(em.outputs[0], mixs.inputs[2])
nt.links.new(mixs.outputs[0], out.inputs['Surface'])
foam.data.materials.append(fm)
mp.inputs['Location'].default_value = (0, 0, 0)
mp.inputs['Location'].keyframe_insert('default_value', frame=1)
mp.inputs['Location'].default_value = (0, -.8, 0)
mp.inputs['Location'].keyframe_insert('default_value', frame=NF)

# sky: world gives soft warm light, a big dome carries the visible sunset gradient
w = bpy.data.worlds.new('sky')
S.world = w
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (1.0, .55, .32, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = .55
dm = bpy.data.materials.new('dome')
dm.use_nodes = True
dn = dm.node_tree
for n in list(dn.nodes):
    dn.nodes.remove(n)
o_ = dn.nodes.new('ShaderNodeOutputMaterial')
e_ = dn.nodes.new('ShaderNodeEmission')
tcd = dn.nodes.new('ShaderNodeTexCoord')
spd = dn.nodes.new('ShaderNodeSeparateXYZ')
mr = dn.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -20, 300
rp = dn.nodes.new('ShaderNodeValToRGB')
cr = rp.color_ramp
cr.elements[0].position, cr.elements[0].color = .06, (1.0, .62, .18, 1)
e2 = cr.elements.new(.12)
e2.color = (1.0, .38, .22, 1)
e3 = cr.elements.new(.3)
e3.color = (.62, .22, .42, 1)
cr.elements[-1].position, cr.elements[-1].color = .65, (.24, .13, .4, 1)
dn.links.new(tcd.outputs['Object'], spd.inputs[0])
dn.links.new(spd.outputs['Z'], mr.inputs['Value'])
dn.links.new(mr.outputs['Result'], rp.inputs['Fac'])
nrm = dn.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'
dot = dn.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
dot.inputs[1].default_value = (.05, .985, .055)
disc = dn.nodes.new('ShaderNodeMapRange'); disc.inputs['From Min'].default_value, disc.inputs['From Max'].default_value = .9972, .9984
glow = dn.nodes.new('ShaderNodeMapRange'); glow.inputs['From Min'].default_value, glow.inputs['From Max'].default_value = .93, 1.0
glow.inputs['To Max'].default_value = .55
sunc = dn.nodes.new('ShaderNodeRGB'); sunc.outputs[0].default_value = (1.0, .78, .32, 1)
m1 = dn.nodes.new('ShaderNodeMath'); m1.operation = 'ADD'
mx = dn.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'
sm_ = dn.nodes.new('ShaderNodeVectorMath'); sm_.operation = 'SCALE'
dn.links.new(tcd.outputs['Object'], nrm.inputs[0])
dn.links.new(nrm.outputs[0], dot.inputs[0])
dn.links.new(dot.outputs['Value'], disc.inputs['Value'])
dn.links.new(dot.outputs['Value'], glow.inputs['Value'])
dn.links.new(disc.outputs['Result'], m1.inputs[0])
dn.links.new(glow.outputs['Result'], m1.inputs[1])
dn.links.new(sunc.outputs[0], sm_.inputs[0])
dn.links.new(m1.outputs[0], sm_.inputs['Scale'])
dn.links.new(rp.outputs['Color'], mx.inputs['A'])
dn.links.new(sm_.outputs[0], mx.inputs['B'])
mx.inputs['Factor'].default_value = 1.0
dn.links.new(mx.outputs['Result'], e_.inputs['Color'])
e_.inputs['Strength'].default_value = 1.0
dn.links.new(e_.outputs[0], o_.inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=300, location=(0, 0, 0), segments=48, ring_count=24)
dome = bpy.context.active_object
dome.name = 'dome'
dome.data.materials.append(dm)
dome.visible_shadow = False
dome.parent = root
# lights
bpy.ops.object.light_add(type='SUN', location=(0, 0, 10), rotation=(math.radians(74), 0, math.radians(-155)))
key_l = bpy.context.active_object
key_l.data.energy, key_l.data.color, key_l.data.angle = 5.0, (1, .62, .32), math.radians(4)
bpy.ops.object.light_add(type='AREA', location=(2, -4, 2.2))
fill = bpy.context.active_object
fill.data.energy, fill.data.size, fill.data.color = 120, 4, (1.0, .72, .75)
fill.rotation_euler = (math.radians(75), 0, math.radians(20))
fill.parent = root
fill.location = (1.2, -3.0, 1.8)
rimh = bpy.data.objects.new('rimtarget', None)

# gulls
def gull(i, x0, y0, z0, vx):
    g = empty(f'gull{i}', (x0, y0, z0))
    wm = mat(f'gw{i}', (.97, .92, .9), .6)
    sphere('gb', (0, 0, 0), (.16, .06, .05), wm, g)
    wings = []
    for s_ in (1, -1):
        p = empty('wing', (0, s_ * .05, .01), g)
        sphere('w', (0, s_ * .24, 0), (.11, .26, .012), wm, p)
        wings.append((p, s_))
    for f in range(1, NF + 1, 2):
        t = (f - 1) / FPS
        g.location = (x0 + (vx + SPEED) * t, y0 + 0, z0 + .15 * math.sin(t * .8 + i))
        g.keyframe_insert('location', frame=f)
        for p, s_ in wings:
            p.rotation_euler = (s_ * math.radians(34) * math.sin(t * 7 + i), 0, 0)
            p.keyframe_insert('rotation_euler', frame=f)
    g.rotation_euler = (0, 0, 0)
    g.scale = (3, 3, 3)
for i, (x0, y0, z0, vx) in enumerate([(5, 14, 5, .5), (9, 20, 6.5, .35), (-2, 12, 4.2, .6), (14, 24, 7.2, .4)]):
    gull(i, x0, y0, z0, vx)

# camera with five shots
cam_d = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_d)
S.collection.objects.link(cam)
S.camera = cam
tgt = empty('camtarget', (0, 0, 0.8), root)
tgt.location = (0.05, 0, 0.82)
cam_d.sensor_fit = 'VERTICAL'
cam_d.sensor_height = 36
cam_d.dof.use_dof = True
cam_d.dof.focus_object = tgt
con = cam.constraints.new('TRACK_TO')
con.target, con.track_axis, con.up_axis = tgt, 'TRACK_NEGATIVE_Z', 'UP_Y'
SHOTS = [  # (start s, end s, offset start, offset end, focal, fstop)
    (0, 6, (2.0, -5.5, 1.1), (1.4, -4.4, 1.0), 36, 16),
    (6, 14, (2.4, -1.9, .85), (1.8, -1.6, .85), 46, 5.6),
    (14, 22, (1.7, -1.05, 1.05), (1.45, -.95, 1.05), 52, 2.4),
    (22, 27, (-2.3, -.8, .5), (-2.0, -.6, .55), 34, 6.3),
    (27, 30, (2.0, -5.5, 1.1), (2.0, -5.5, 1.1), 36, 16),
]
for (a, b, o1, o2, foc, fs) in SHOTS:
    for ts, off in ((a, o1), (b, o2)):
        f = max(1, int(ts * FPS + (0 if ts == a else -1)) + (1 if ts == a else 1))
        f = min(NF, f)
        cam.location = (SPEED * (f - 1) / FPS + off[0], off[1], off[2])
        cam.keyframe_insert('location', frame=f)
        cam_d.lens = foc
        cam_d.keyframe_insert('lens', frame=f)
        cam_d.dof.aperture_fstop = fs
        cam_d.dof.keyframe_insert('aperture_fstop', frame=f)
# cuts: linear inside a shot, constant (a hard cut) from the last key of a shot to the first key of the next
def _fcurves(idb):
    act = idb.animation_data.action
    if hasattr(act, 'fcurves'):
        return list(act.fcurves)
    return [fc for l in act.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]


cut_frames = {min(NF, int(b * FPS - 1) + 1) for (_, b, *_r) in SHOTS[:-1]}
for idb in (cam, cam_d):
    if not idb.animation_data:
        continue
    for fc in _fcurves(idb):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if int(kp.co[0]) in cut_frames else 'LINEAR'
# ---------- render settings ----------
S.render.engine = 'CYCLES'
S.cycles.device = 'CPU'
S.cycles.samples = SAMPLES
S.cycles.use_denoising = True
S.cycles.max_bounces = 6
S.render.resolution_x, S.render.resolution_y = RES
S.render.resolution_percentage = 100
S.view_settings.exposure = -.6
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Medium High Contrast'
S.render.image_settings.file_format = 'PNG'
S.render.film_transparent = False
S.render.threads_mode = 'AUTO'


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    mode = sys.argv[-2] if len(sys.argv) > 2 and sys.argv[-2] in ('still',) else (sys.argv[-1] if sys.argv[-1] == 'anim' else None)
    blend = os.path.join(HERE, 'ghost_boy_beach_walk.blend')
    if mode == 'still':
        f = int(sys.argv[-1])
        S.frame_set(f)
        S.render.filepath = os.path.join(OUTDIR, f'still_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
    elif mode == 'anim':
        S.render.filepath = os.path.join(OUTDIR, 'f_')
        S.frame_step = 2
        S.render.use_overwrite = False
        S.render.use_placeholder = True
        bpy.ops.render.render(animation=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend)


if __name__ == '__main__' or 'bpy' in sys.modules and not hasattr(sys, 'ps1'):
    main()
