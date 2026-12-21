"""Shared kit for the Ghost Boy episodes: materials, kid rig (Jay-Tee, Rachel, Ghost Boy), helpers.
Characters face +X. Origin at the feet. Rig dict keys: root, bob, torso, head, hipL/hipR, shL/shR, eyes, mouth_open, smile.
"""
import bpy, math


def mat(name, col, rough=.5, sss=0.0, emit=None, emit_str=0.0, coat=0.0, metal=0.0):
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
    if metal:
        b.inputs['Metallic'].default_value = metal
    return m


def smooth(o):
    if o.type == 'MESH':
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def sphere(name, loc, sc, m, parent=None, seg=32, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name, o.scale = name, sc
    o.data.materials.append(m)
    smooth(o)
    if parent:
        o.parent = parent
    return o


def box(name, loc, size, m, parent=None, rot=(0, 0, 0), bevel=.012):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name, o.scale = name, size
    o.data.materials.append(m)
    if bevel:
        bv = o.modifiers.new('bev', 'BEVEL')
        bv.width, bv.segments = bevel / max(size) if max(size) else bevel, 3
    if parent:
        o.parent = parent
    return o


def cyl(name, loc, r, d, m, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    smooth(o)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


def curve(name, pts, bevel, m, parent=None, loc=(0, 0, 0)):
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions = '3D'
    c.bevel_depth = bevel
    c.bevel_resolution = 6
    sp = c.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (*v, 1)
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    c.materials.append(m)
    if parent:
        o.parent = parent
    return o


def torus(name, loc, major, minor, m, parent=None, rot=(0, 0, 0), sc=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, location=loc, rotation=rot,
                                     major_segments=40, minor_segments=14)
    o = bpy.context.active_object
    o.name, o.scale = name, sc
    o.data.materials.append(m)
    smooth(o)
    if parent:
        o.parent = parent
    return o


# ---------- kid rig ----------
M = {}


def mats():
    if M:
        return M
    M['eye'] = mat('eye', (.01, .008, .015), .3, coat=.35)
    M['glint'] = mat('glint', (1, 1, 1), .2, emit=(1, 1, 1), emit_str=6)
    M['lilac'] = mat('lilac', (.78, .7, 1), .2, emit=(.78, .7, 1), emit_str=4)
    M['blush'] = mat('blush', (.9, .42, .45), .6)
    M['mouth'] = mat('mouth', (.08, .03, .04), .5)
    M['mouthin'] = mat('mouthin', (.35, .05, .1), .5)
    M['num'] = mat('num', (.98, .92, .85), .8)
    return M


def kid(name, style):
    """style: dict(skin, hair, hair_kind('curly'|'bun'), hood(color or None), jacket, jacket2, top, bottom, shoe,
    scarf(color or None), brow)"""
    m = mats()
    skin = mat(name + '_skin', style['skin'], .42, sss=.3, coat=.1)
    hair = mat(name + '_hair', style['hair'], .55)
    jacket = mat(name + '_jacket', style['jacket'], .65)
    sleeve = mat(name + '_sleeve', style.get('sleeve', style['jacket']), .65)
    top = mat(name + '_top', style['top'], .75)
    bottom = mat(name + '_bottom', style['bottom'], .8)
    shoe = mat(name + '_shoe', style['shoe'], .55)
    r = {}
    root = empty(name, (0, 0, 0))
    bob = empty('bob', (0, 0, 0), root)
    HIP, SH = .34, .62
    for side, y in (('L', .1), ('R', -.1)):
        p = empty(f'hip{side}', (0, y, HIP), bob)
        sphere('leg', (0, 0, -.14), (.085, .085, .18), bottom if style.get('long_legs', True) else skin, p)
        sphere('shoe', (.045, 0, -.30), (.13, .085, .06), shoe, p)
        r['hip' + side] = p
    torso = empty('torso', (0, 0, 0), bob)
    sphere('jacket', (0, 0, .5), (.19, .18, .22), jacket, torso)
    sphere('top', (.07, 0, .47), (.15, .14, .17), top, torso)
    if style.get('number'):
        txt = bpy.data.curves.new('num', 'FONT')
        txt.body, txt.size, txt.extrude, txt.align_x, txt.align_y = '21', .1, .004, 'CENTER', 'CENTER'
        tn = bpy.data.objects.new('num21', txt)
        bpy.context.scene.collection.objects.link(tn)
        tn.location, tn.rotation_euler = (.216, 0, .46), (math.radians(90), 0, math.radians(90))
        tn.parent = torso
        txt.materials.append(m['num'])
    for side, y in (('L', .22), ('R', -.22)):
        p = empty(f'sh{side}', (0, y, SH), bob)
        sphere('arm', (0, 0, -.13), (.075, .075, .17), sleeve, p)
        if style.get('cuff'):
            cyl('cuff', (0, 0, -.24), .078, .045, mat(name + '_cuff', style['cuff'], .6), parent=p)
        sphere('hand', (0, 0, -.30), (.065, .065, .065), skin, p)
        r['sh' + side] = p
    head = empty('head', (0, 0, .95), bob)
    sphere('face', (0, 0, 0), (.30, .29, .28), skin, head, seg=64)
    eyes = []
    for s_ in (1, -1):
        e = empty('eye', (0, 0, 0), head)
        sphere('eyeb', (.268, s_ * .115, .02), (.03, .05, .075), m['eye'], e)
        sphere('glint', (.292, s_ * .106, .06), (.012, .012, .014), m['glint'], e, seg=16)
        sphere('glintL', (.288, s_ * .124, -.02), (.008, .008, .008), m['lilac'], e, seg=12)
        eyes.append(e)
        sphere('cheek', (.25, s_ * .19, -.07), (.02, .05, .035), m['blush'], head)
        bw = mat(name + '_brow', style['hair'], .6)
        b = sphere('brow', (.28, s_ * .115, .13), (.012, .05, .01), bw, head, seg=16)
        r.setdefault('brows', []).append(b)
    pts = [(.286, yy, -.085 + .03 * (yy / .06) ** 2) for yy in [(-.06 + .015 * i) for i in range(9)]]
    r['smile'] = curve('smile', pts, .0065, m['mouth'], head)
    mo = sphere('mouth_open', (.28, 0, -.095), (.01, .035, .001), m['mouthin'], head, seg=20)
    r['mouth_open'] = mo
    # hair
    if style['hair_kind'] == 'curly':
        import random
        rnd = random.Random(5)
        for i in range(34):
            a = rnd.uniform(0, 2 * math.pi)
            e_ = rnd.uniform(.15, 1.15)
            rr = .31
            x, y, z = rr * math.cos(a) * math.sin(e_) * 1.0 - .03, rr * math.sin(a) * math.sin(e_) * .95, rr * math.cos(e_) * .98
            if x > .2 and z < .22:
                continue
            if z < .05:
                continue
            s = rnd.uniform(.06, .095)
            sphere('c', (x, y, z + .0), (s, s, s), hair, head, seg=14)
        sphere('curl_a', (.08, -.02, .32), (.13, .09, .065), hair, head)
        sphere('curl_b', (.17, .03, .29), (.06, .055, .05), hair, head)
        sphere('fringe', (.17, 0, .22), (.11, .22, .07), hair, head)
    else:  # bun
        sphere('bun', (-.08, 0, .40), (.17, .17, .15), hair, head)
        sphere('cap', (-.01, 0, .12), (.30, .285, .2), hair, head, seg=40)
        sphere('front', (.1, 0, .21), (.17, .24, .085), hair, head)
    if style.get('hood'):
        hm = mat(name + '_hood', style['hood'], .7)
        torus('hoodroll', (-.04, 0, .64), .13, .055, hm, torso, sc=(1, 1.05, .8))
        sphere('hoodback', (-.17, 0, .62), (.1, .2, .1), hm, torso)
    ears = mat(name + '_ear', style['skin'], .5)
    for s_ in (1, -1):
        sphere('ear', (0, s_ * .295, -.01), (.045, .02, .06), ears, head)
    if style.get('scarf'):
        sc = mat(name + '_scarf', style['scarf'], .85)
        torus('scarf', (.02, 0, .67), .14, .06, sc, torso, sc=(1.0, 1.05, .8))
        sphere('scarftail', (.17, .1, .5), (.035, .075, .21), sc, torso, rot=(0, 0, 0))
    r.update(root=root, bob=bob, torso=torso, head=head, eyes=eyes)
    return r
