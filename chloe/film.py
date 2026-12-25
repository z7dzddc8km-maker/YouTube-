"""Chloe and the Rainbow Unicorn, built and rendered in Blender (bpy + Cycles).
   python3 chloe/film.py frames N I [--size 0.5 --spp 8]   render part I of N into out/
   python3 chloe/film.py stills t1 t2 ...                  test pictures at times (seconds)
Story and timing come from script.json and voice/words.json."""
import bpy, bmesh, math, random, json, os, sys
from mathutils import Vector, Matrix, Euler, noise

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, TOTAL = 24, 85.0
S, C, PI = math.sin, math.cos, math.pi
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def vlerp(a, b, k): return Vector(a).lerp(Vector(b), k)

# ---------------------------------------------------------------- timeline
SCRIPT = json.load(open(os.path.join(HERE, "script.json")))
try:
    WORDS = json.load(open(os.path.join(HERE, "voice", "words.json")))
except FileNotFoundError:
    WORDS = [[[i * .36, i * .36 + .3, w] for i, w in enumerate(t.split())] for _, _, t in SCRIPT]
def timeline():
    """Each line starts after a short pause; spare time becomes breathing room for the action."""
    durs = [m[-1][1] + .25 for m in WORDS]
    extra = {"trail": .5, "peek": 1.2, "arrive": 1.6, "lick": 1.2, "mount": 1.8, "float": 2.2, "leap": 3.0,
             "cheer": 1.5, "home": 1.2, "end": .8}
    pads = []
    for i, (scene, _, _) in enumerate(SCRIPT):
        last = i + 1 == len(SCRIPT) or SCRIPT[i + 1][0] != scene
        pads.append(.25 + (extra.get(scene, .4) if last else 0))
    spare = TOTAL - sum(durs) - sum(pads)
    if spare >= 0:
        pads = [p + spare * p / sum(pads) for p in pads]
    lines, scenes, t = [], [], 0.0
    for i, (scene, who, text) in enumerate(SCRIPT):
        lines.append(dict(start=t + .2, who=who, marks=WORDS[i], scene=scene))
        d = durs[i] + pads[i]
        if scenes and scenes[-1][0] == scene: scenes[-1][2] += d
        else: scenes.append([scene, t, d])
        t += d
    return lines, scenes, t
LINES, SCENES, LENGTH = timeline()

def speaking(t, who):
    for l in LINES:
        if l["who"] == who:
            for a, b, w in l["marks"]:
                if l["start"] + a <= t <= l["start"] + b:
                    return .25 + .75 * abs(S((t - l["start"] - a) / max(b - a, .05) * PI * max(1, len(w) // 3)))
    return 0.0

# ---------------------------------------------------------------- blender basics
bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene

def lin(h):
    def f(c): c /= 255; return c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4
    return (f(int(h[0:2], 16)), f(int(h[2:4], 16)), f(int(h[4:6], 16)), 1.0)

MATS = {}
def mat(h, rough=.45, emit=0.0, sss=0.0, metal=0.0, coat=0.0, name=None):
    key = name or (h, rough, emit, sss, metal, coat)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(str(key)); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(h)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Scale"].default_value = .08
    if emit:
        b.inputs["Emission Color"].default_value = lin(h)
        b.inputs["Emission Strength"].default_value = emit
    MATS[key] = m
    return m

COLL = {}
def coll(name):
    if name not in COLL:
        COLL[name] = bpy.data.collections.new(name); SC.collection.children.link(COLL[name])
    return COLL[name]

def empty(parent=None, loc=(0, 0, 0), c="chars", name="j"):
    o = bpy.data.objects.new(name, None); coll(c).objects.link(o); o.parent = parent; o.location = loc
    return o

def obj(mesh, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), c="chars", m=None):
    o = bpy.data.objects.new(mesh.name, mesh); coll(c).objects.link(o)
    o.parent = parent; o.location = loc; o.scale = scale; o.rotation_euler = rot
    if m:
        if not mesh.materials: mesh.materials.append(m)
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    return o

def finish(bm, name="m", smooth=True):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return me

CACHE = {}
def sphere_mesh(seg=32):
    if seg not in CACHE:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1.0)
        CACHE[seg] = finish(bm, f"sphere{seg}")
        CACHE[seg].materials.append(mat("ffffff"))
    return CACHE[seg]

def ball(parent, loc, size, m, c="chars", rot=(0, 0, 0), seg=32):
    return obj(sphere_mesh(seg), parent, loc, size, rot, c, m)

def lathe(profile, seg=40, name="lathe"):
    """profile: [(radius, z)] from bottom to top; closed at both ends."""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        rings.append([bm.verts.new((r * C(2 * PI * i / seg), r * S(2 * PI * i / seg), z)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me = finish(bm, name); me.materials.append(mat("ffffff"))
    return me

def capsule(r1, r2, length):
    """Hangs downward from the joint: radius r1 at z=0, r2 at z=-length."""
    key = ("cap", r1, r2, length)
    if key not in CACHE:
        p = [(r2 * C(a), -length + r2 * S(a)) for a in [-PI / 2 + i * PI / 16 + .001 for i in range(9)]]
        p += [(r1 * C(a), r1 * S(a)) for a in [i * PI / 16 for i in range(8)] + [PI / 2 - .02]]
        CACHE[key] = lathe(p, 28, "capsule")
    return CACHE[key]

def rbox(size, bevel=.1, name="rbox"):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=4, profile=.5, affect="EDGES")
    me = finish(bm, name); me.materials.append(mat("ffffff"))
    return me

def blob(parts, voxel, smooth=6, name="blob", lumps=0.0, lump_scale=3.0):
    """Melt several ellipsoids [(centre, radii)] into one smooth skin."""
    bm = bmesh.new()
    for c, r in parts:
        for v in bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=18, radius=1.0)["verts"]:
            v.co = Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2])) + Vector(c)
    me = finish(bm, name)
    o = bpy.data.objects.new("tmp", me); SC.collection.objects.link(o)
    md = o.modifiers.new("r", "REMESH"); md.mode = "VOXEL"; md.voxel_size = voxel
    if smooth:
        sm = o.modifiers.new("s", "SMOOTH"); sm.iterations = smooth; sm.factor = .6
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o)
    if lumps:
        out.update()
        normals = [v.normal.copy() for v in out.vertices]
        for v, n in zip(out.vertices, normals):
            v.co += n * noise.noise(v.co * lump_scale) * lumps
    for p in out.polygons: p.use_smooth = True
    out.materials.clear(); out.materials.append(mat("ffffff"))
    return out

def strand(parent, pts, radius, m, c="chars", taper=True, res=10):
    cu = bpy.data.curves.new("strand", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius
    cu.bevel_resolution = 3; cu.resolution_u = res; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for i, (bp, p) in enumerate(zip(sp.bezier_points, pts)):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = "AUTO"
        k = i / (len(pts) - 1)
        bp.radius = 1.0 if not taper else (.7 + .5 * S(PI * k * .8)) * (1 - .9 * k ** 3)
    cu.materials.append(m)
    o = bpy.data.objects.new("strand", cu); coll(c).objects.link(o); o.parent = parent
    return o

# ---------------------------------------------------------------- Chloe
def build_chloe():
    g = {}
    skin = mat("f3c09a", .5, sss=.35); hair = mat("8a4a1f", .38, coat=.3); dress = mat("ff4f9e", .55)
    dress2 = mat("8a55e8", .5); white = mat("fbfbff", .25, coat=.5); sole = mat("ff8ac0", .5)
    root = g["root"] = empty(name="chloe")
    for k in (-1, 1):
        hip = g[f"hip{k}"] = empty(root, (k * .15, 0, .74))
        obj(capsule(.125, .1, .34), hip, m=skin)
        knee = g[f"knee{k}"] = empty(hip, (0, 0, -.34))
        obj(capsule(.1, .085, .3), knee, m=skin)
        obj(capsule(.095, .095, .06), knee, (0, 0, -.24), m=white)
        ball(knee, (0, -.07, -.34), (.14, .22, .11), white)
        ball(knee, (0, -.07, -.415), (.145, .225, .045), sole)
    torso = g["torso"] = empty(root, (0, 0, .74))
    obj(lathe([(.02, -.14), (.46, -.13), (.485, -.09), (.44, -.04), (.34, .1), (.25, .26), (.235, .38), (.27, .52),
               (.25, .66), (.15, .74), (.05, .76)], 48, "dress"), torso, scale=(1, .82, 1), m=dress)
    obj(lathe([(.475, -.135), (.497, -.105), (.475, -.075)], 48, "hem"), torso, scale=(1, .82, 1), m=dress2)
    obj(lathe([(.238, .24), (.258, .28), (.238, .32)], 48, "belt"), torso, scale=(1, .84, 1), m=dress2)
    for k in (-1, 1):
        ball(torso, (k * .09, -.215, .66), (.11, .035, .06), white, rot=(0, k * .5, 0))
    ball(torso, (0, -.22, .46), (.06, .03, .06), mat("ffd83a", .25, emit=.6))
    for k in (-1, 1):
        sh = g[f"sh{k}"] = empty(torso, (k * .27, 0, .6))
        ball(sh, (0, 0, -.03), (.135, .13, .13), dress2)
        obj(capsule(.09, .075, .26), sh, m=skin)
        el = g[f"el{k}"] = empty(sh, (0, 0, -.26))
        obj(capsule(.075, .065, .22), el, m=skin)
        ball(el, (0, 0, -.3), (.095, .08, .11), skin)
        ball(el, (-k * .075, -.03, -.28), (.04, .04, .06), skin, rot=(0, k * .6, 0))
    head = g["head"] = empty(torso, (0, 0, .74))
    ball(head, (0, 0, .06), (.1, .1, .12), skin)
    ball(head, (0, 0, .5), (.5, .46, .47), skin, seg=64)
    ball(head, (0, -.02, .38), (.43, .42, .33), skin, seg=48)
    for k in (-1, 1):
        ball(head, (k * .49, .02, .44), (.075, .06, .11), skin)
    ball(head, (0, -.463, .42), (.05, .045, .04), skin)
    # eyes
    for k in (-1, 1):
        e = g[f"eye{k}"] = empty(head, (k * .185, -.418, .52))
        e.rotation_euler = (-.05, 0, k * .2)
        ball(e, (0, 0, 0), (.125, .055, .14), mat("ffffff", .12, emit=.12))
        ir = g[f"iris{k}"] = empty(e, (-k * .008, -.047, -.008))
        ball(ir, (0, 0, 0), (.082, .018, .096), mat("2f6fd8", .1, emit=.15, coat=1))
        ball(ir, (0, -.012, 0), (.047, .012, .056), mat("0c0a14", .08, coat=1))
        ball(ir, (.028, -.023, .034), (.024, .008, .026), mat("ffffff", .2, emit=3))
        ball(ir, (-.022, -.023, -.03), (.01, .006, .011), mat("ffffff", .2, emit=2))
        g[f"lash{k}"] = strand(e, [(-.125 * k, -.02, .06), (-.04 * k, -.07, .132), (.07 * k, -.06, .125), (.145 * k, -.01, .08)],
                               .016, mat("3a1c0c", .5))
        g[f"shut{k}"] = strand(head, [(k * .185 - .11, -.452, .52), (k * .185, -.478, .485), (k * .185 + .11, -.452, .52)],
                               .016, mat("3a1c0c", .5), taper=False)
        g[f"brow{k}"] = empty(head, (k * .19, -.435, .71))
        strand(g[f"brow{k}"], [(-.09, .02, -.01), (0, -.012, .022), (.09, .025, 0)], .017, hair)
        ball(head, (k * .29, -.365, .35), (.085, .022, .055), mat("ff8f8f", .7), rot=(0, 0, k * .6))
    g["smile"] = strand(head, [(-.12, -.44, .295), (-.05, -.462, .258), (.05, -.462, .258), (.12, -.44, .295)],
                        .016, mat("a83244", .4), taper=False)
    mo = g["mouth"] = empty(head, (0, -.442, .265))
    ball(mo, (0, 0, 0), (.1, .04, .085), mat("5a1220", .5))
    ball(mo, (0, -.012, -.04), (.065, .035, .035), mat("ff6a7a", .4))
    ball(mo, (0, -.022, .052), (.07, .026, .02), white)
    # hair: one melted shape, open at the face
    parts = [((0, .06, .66), (.545, .5, .43)), ((0, .17, .5), (.53, .4, .46)), ((0, .24, .32), (.45, .3, .3))]
    parts += [((x, -.3, z), (r, r * .7, r * .62)) for x, z, r in
              ((-.33, .83, .2), (-.16, .89, .23), (.04, .91, .22), (.23, .87, .2), (.37, .8, .15))]
    parts += [((k * .46, -.1, .62), (.13, .2, .27)) for k in (-1, 1)]
    obj(blob(parts, .03, 8), head, m=hair)
    for i in range(11):
        a = (i - 5) * .11
        strand(head, [(a * .7, -.1, 1.09 - a * a * .25), (a * 1.0 + .05, -.37, .98 - a * a * .3), (a * .95 + .14, -.455, .8 - a * a * .25)],
               .026, hair)
    for k in (-1, 1):
        pt = g[f"pig{k}"] = empty(head, (k * .5, .1, .62))
        ball(pt, (k * .04, 0, 0), (.09, .1, .1), mat("ffd83a", .3, coat=.6))
        rnd = random.Random(7 + k)
        for i in range(14):
            ox, oy = rnd.uniform(-.06, .06), rnd.uniform(-.07, .07)
            strand(pt, [(k * .07, 0, 0), (k * .25 + ox, oy, -.1), (k * .24 + ox * 1.6, oy * 1.5, -.36), (k * .32 + ox, oy, -.55 + rnd.uniform(-.06, .06))],
                   .045, hair)
    return g

# ---------------------------------------------------------------- Pip the unicorn
def rainbow_mat():
    m = mat("ffffff", .42, coat=.35, sss=.15, name="rainbowbody")
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Object"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
    mr.inputs["From Min"].default_value = -.85; mr.inputs["From Max"].default_value = .85
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    cols = ["ff4050", "ff9228", "ffdc3c", "45d86a", "35aaff", "9a62f0"]
    el = ramp.color_ramp.elements
    el[0].position, el[0].color = .08, lin(cols[0]); el[1].position, el[1].color = .92, lin(cols[-1])
    for i, col in enumerate(cols[1:-1]):
        e = el.new(.25 + i * .168); e.color = lin(col)
    nt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    return m

def build_unicorn():
    g = {}
    white = mat("fff6fb", .42, sss=.25, coat=.2); pink = mat("ffb6d4", .45, sss=.3); gold = mat("ffc738", .22, metal=1, emit=.12)
    pinks = [mat("ff2f9e", .28, emit=.18, coat=.6), mat("ff62bc", .28, emit=.22, coat=.6),
             mat("ff9ad6", .25, emit=.3, coat=.6), mat("e8218a", .3, emit=.1, coat=.6)]
    glit = mat("fff0ff", .1, emit=5)
    root = g["root"] = empty(name="pip")
    body = g["body"] = empty(root, (0, 0, 1.22))
    obj(blob([((0, -.45, .02), (.46, .48, .47)), ((0, 0, -.03), (.43, .65, .4)), ((0, .45, .03), (.47, .46, .46)),
              ((0, -.6, .2), (.3, .3, .35))], .035, 8), body, m=rainbow_mat())
    legcols = ["ff5560", "ffa232", "3fb4ff", "a06cf0"]
    for i, (lx, ly) in enumerate(((-.25, -.52), (.25, -.52), (-.25, .52), (.25, .52))):
        hip = g[f"hip{i}"] = empty(body, (lx, ly, -.1))
        col = mat(legcols[i], .42, coat=.35, sss=.15)
        ball(hip, (0, 0, -.08), (.18, .23, .3), col)
        obj(capsule(.15, .1, .46), hip, (0, 0, -.06), m=col)
        kn = g[f"knee{i}"] = empty(hip, (0, 0, -.52))
        obj(capsule(.105, .085, .4), kn, m=white)
        obj(lathe([(.02, -.6), (.15, -.595), (.155, -.55), (.125, -.46), (.1, -.42), (.02, -.41)], 32, "hoof"), kn, (0, -.01, 0), m=gold)
        for j in range(9):
            a = j / 9 * 2 * PI
            strand(kn, [(.085 * C(a), .085 * S(a), -.32), (.14 * C(a), .14 * S(a), -.41), (.165 * C(a), .165 * S(a), -.47)], .03, pinks[2])
    neck = g["neck"] = empty(body, (0, -.6, .22))
    obj(blob([((0, 0, 0), (.27, .3, .3)), ((0, -.04, .24), (.22, .25, .27)), ((0, -.08, .48), (.19, .21, .24)),
              ((0, -.1, .68), (.17, .19, .2))], .028, 8), neck, m=white)
    head = g["head"] = empty(neck, (0, -.1, .74))
    obj(blob([((0, 0, .1), (.34, .34, .33)), ((0, -.24, -.01), (.25, .3, .23)), ((0, -.42, -.05), (.23, .2, .2))], .022, 10), head, m=white)
    ball(head, (0, -.49, -.06), (.232, .165, .17), pink)
    for k in (-1, 1):
        ball(head, (k * .09, -.635, -.03), (.034, .02, .045), mat("b8486e", .5), rot=(0, k * .4, 0))
        e = g[f"eye{k}"] = empty(head, (k * .262, -.225, .17))
        e.rotation_euler = (0, 0, k * .72)
        ball(e, (0, 0, 0), (.108, .05, .138), mat("ffffff", .1, emit=.1))
        ir = empty(e, (-k * .006, -.04, -.008))
        ball(ir, (0, 0, 0), (.082, .02, .108), mat("6a3fd0", .08, emit=.18, coat=1))
        ball(ir, (0, -.013, 0), (.046, .013, .064), mat("0c0a14", .08, coat=1))
        ball(ir, (.03, -.026, .038), (.026, .008, .03), mat("ffffff", .2, emit=3))
        ball(ir, (-.022, -.026, -.035), (.012, .006, .013), mat("ffffff", .2, emit=2))
        lash = mat("301038", .5)
        g[f"lash{k}"] = empty(e)
        strand(g[f"lash{k}"], [(-.11 * k, -.02, .05), (0, -.055, .14), (.11 * k, -.01, .085)], .015, lash)
        for j, (x, z) in enumerate(((.075, .12), (.11, .085), (.125, .04))):
            strand(g[f"lash{k}"], [(x * k, -.03, z), ((x + .05) * k, -.05, z + .035), ((x + .09) * k, -.04, z + .08)], .012, lash)
        g[f"shut{k}"] = strand(head, [(k * .2, -.34, .17), (k * .28, -.285, .12), (k * .345, -.17, .17)], .016, lash, taper=False)
        ear = empty(head, (k * .2, .1, .37)); ear.rotation_euler = (-.1, k * .35, 0); g[f"ear{k}"] = ear
        obj(lathe([(.02, -.03), (.105, .02), (.09, .14), (.05, .23), (.008, .3)], 24, "ear"), ear, scale=(1, .65, 1), m=white)
        obj(lathe([(.01, .03), (.058, .06), (.048, .15), (.006, .24)], 24, "earin"), ear, (0, -.052, 0), (1, .35, 1), m=pink)
        strand(head, [(k * .205, -.45, -.12), (k * .14, -.585, -.16), (0, -.655, -.165)], .011, mat("a0325c", .5), taper=False)
    g["jaw"] = empty(head, (0, -.53, -.17))
    ball(g["jaw"], (0, -.03, 0), (.1, .07, .045), mat("7a1a3a", .5))
    horn = empty(head, (0, -.14, .39)); horn.rotation_euler = (.32, 0, 0)
    obj(lathe([(.09, -.05), (.082, .06), (.064, .2), (.042, .36), (.02, .5), (.004, .57)], 24, "horn"), horn, m=gold)
    for start in (0, PI):
        strand(horn, [((.094 - .15 * z) * C(start + z * 17), (.094 - .15 * z) * S(start + z * 17), z) for z in [i * .025 for i in range(22)]],
               .019, mat("fff0a0", .2, metal=1, emit=.35))
    rnd = random.Random(31)
    g["mane"] = []
    def lock(parent, a, b, cpt, r, mi, i):
        o = strand(parent, [a, b, cpt], r, pinks[mi % 4])
        g["mane"].append((o, i, [Vector(a), Vector(b), Vector(cpt)]))
    for i in range(90):                                   # down the back of the neck, falling to one side
        k = i / 89; z = .02 + k * .72; y = .29 - .17 * k
        x = rnd.uniform(-.09, .09); side = 1 if rnd.random() < .7 else -1
        lock(neck, (x * .5, y - .08, z + .12), (x + side * .19, y + .1, z + .02), (x + side * rnd.uniform(.2, .34), y + rnd.uniform(.08, .26), z - rnd.uniform(.14, .36)),
             rnd.uniform(.028, .05), i, i)
    for i in range(30):                                   # forelock and crown
        x = rnd.uniform(-.15, .15)
        lock(head, (x * .5, -.02, .43), (x * 1.4 + .09, -.19, .47 + rnd.uniform(-.03, .05)), (x * 1.5 + .3, -.2 + rnd.uniform(-.08, .08), .27 + rnd.uniform(-.08, .08)),
             rnd.uniform(.02, .034), i, i + 90)
        lock(head, (x * .6, .05, .42), (x * 1.3, .3, .4), (x * 1.8, .4 + rnd.uniform(-.05, .08), .1), rnd.uniform(.03, .048), i + 1, i + 120)
    tail = g["tail"] = empty(body, (0, .84, .16))
    for i in range(70):
        x, z = rnd.uniform(-.1, .1), rnd.uniform(-.1, .1)
        lock(tail, (x * .3, -.05, z * .3), (x * 1.6, .36 + rnd.uniform(-.05, .1), -.08 + z), (x * 2.2, .42 + rnd.uniform(-.12, .24), -.78 + rnd.uniform(-.2, .15)),
             rnd.uniform(.03, .055), i, i + 150)
    g["glit"] = []
    tri = sphere_mesh(8)
    for i in range(170):
        if i < 90:
            par = neck; p = (rnd.choice((-1, 1, 1)) * rnd.uniform(.14, .34), rnd.uniform(.12, .42), rnd.uniform(-.1, .85))
        elif i < 115:
            par = head; p = (rnd.uniform(-.05, .34), rnd.uniform(-.24, .4), rnd.uniform(.3, .52))
        else:
            par = tail; p = (rnd.uniform(-.2, .2), rnd.uniform(.2, .6), rnd.uniform(-.85, .1))
        o = obj(tri, par, p, (.01, .01, .01), (0, 0, 0), m=glit)
        g["glit"].append((o, rnd.uniform(0, 6.3), rnd.uniform(.008, .02)))
    return g

# ---------------------------------------------------------------- world
def leaf_mesh():
    bm = bmesh.new()
    pts = [(0, -1, 0), (.55, -.35, .12), (.42, .45, .06), (0, 1, 0), (-.42, .45, .06), (-.55, -.35, .12)]
    vs = [bm.verts.new(p) for p in pts]; mid = bm.verts.new((0, 0, -.06))
    for i in range(6): bm.faces.new((mid, vs[i], vs[(i + 1) % 6]))
    me = finish(bm, "leaf"); me.materials.append(mat("ffffff"))
    return me

def build_tree_proto(n):
    rnd = random.Random(40 + n)
    trunk = lathe([(.34, 0), (.24, .25), (.19, .9), (.17, 1.6), (.13, 2.3), (.02, 2.4)], 20, "trunk")
    parts = [((rnd.uniform(-.7, .7), rnd.uniform(-.6, .6), 2.5 + rnd.uniform(-.3, .7)), (r, r, r * .85))
             for r in [rnd.uniform(.55, .85) for _ in range(9)]] + [((0, 0, 3.3), (.8, .8, .65))]
    core = blob(parts, .09, 3, "canopy", lumps=.14, lump_scale=2.6)
    greens = [("3d9a3f", "5cbb48", "7fcf4e"), ("2f8a52", "43a862", "69c470"), ("57a83a", "7cc444", "a6d957")][n % 3]
    leaf = leaf_mesh(); leaves = []
    verts = [(v.co.copy(), v.normal.copy()) for v in core.vertices]
    for i in range(1100):
        p, nrm = rnd.choice(verts)
        q = nrm.to_track_quat("Z", "Y").to_euler()
        leaves.append((p + nrm * rnd.uniform(.0, .12), (q.x + rnd.uniform(-.7, .7), q.y + rnd.uniform(-.7, .7), q.z + rnd.uniform(-3, 3)),
                       rnd.uniform(.08, .13), greens[i % 3]))
    return trunk, core, greens, leaf, leaves

def build_tree_collection(n):
    trunk, core, greens, leaf, leaves = build_tree_proto(n)
    col = bpy.data.collections.new(f"tree{n}")
    def add(me, m, loc=(0, 0, 0), rot=(0, 0, 0), s=(1, 1, 1)):
        o = bpy.data.objects.new("t", me); col.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = s
        o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
    add(trunk, mat("7a4a2c", .8)); add(core, mat(greens[0], .75))
    for p, r, s, c in leaves:
        add(leaf, mat(c, .55, sss=.1), p, r, (s, s, s))
    return col

def instance(col, loc, scale, yaw, c):
    o = empty(None, loc, c); o.instance_type = "COLLECTION"; o.instance_collection = col
    o.scale = (scale,) * 3; o.rotation_euler = (0, 0, yaw)
    return o

def house(x, y, wall, roof, w=3.0, h=2.6, c="land"):
    obj(rbox((w, 2.2, h), .1), None, (x, y, h / 2), c=c, m=mat(wall, .75))
    bm = bmesh.new(); hw, hd, rh = w / 2 + .25, 1.35, 1.35
    v = [bm.verts.new(p) for p in ((-hw, -hd, 0), (hw, -hd, 0), (hw, hd, 0), (-hw, hd, 0), (-hw, 0, rh), (hw, 0, rh))]
    for f in ((0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)): bm.faces.new([v[i] for i in f])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=.07, segments=3, affect="EDGES")
    me = finish(bm, "roof", False); me.materials.append(mat(roof, .6))
    obj(me, None, (x, y, h), c=c)
    obj(rbox((.34, .34, .9), .05), None, (x + w * .25, y + .2, h + 1.05), c=c, m=mat("b5604a", .8))
    front = y - 1.12
    for dx in (-w * .27, w * .27):
        obj(rbox((.66, .1, .78), .04), None, (x + dx, front, h * .66), c=c, m=mat("fdf8ee", .5))
        obj(rbox((.52, .08, .64), .02), None, (x + dx, front - .03, h * .66), c=c, m=mat("9fd4ff", .08, coat=1))
        obj(rbox((.05, .06, .64), .01), None, (x + dx, front - .07, h * .66), c=c, m=mat("fdf8ee", .5))
        obj(rbox((.52, .06, .05), .01), None, (x + dx, front - .07, h * .66), c=c, m=mat("fdf8ee", .5))
        obj(rbox((.74, .22, .14), .04), None, (x + dx, front - .08, h * .66 - .46), c=c, m=mat("a4633c", .8))
        for i in range(6):
            ball(None, (x + dx - .28 + i * .11, front - .1, h * .66 - .36), (.07, .07, .07),
                 mat(("ff5a8a", "ffd23f", "ffffff")[i % 3], .5), c, seg=12)
    obj(rbox((.62, .12, 1.15), .12), None, (x, front, .58), c=c, m=mat("8a5232", .6))
    ball(None, (x + .18, front - .09, .56), (.045, .045, .045), mat("ffd83a", .2, metal=1), c, seg=12)

def build_land():
    rnd = random.Random(5)
    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-90, -40, 0), (90, -40, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)])
    gm = mat("5aa83c", .9, name="grassground")
    nt = gm.node_tree; nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .45
    ramp = nt.nodes.new("ShaderNodeValToRGB"); tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"]); nt.links.new(nz.outputs["Fac"], ramp.inputs[0])
    el = ramp.color_ramp.elements; el[0].position, el[0].color = .35, lin("4c9a34"); el[1].position, el[1].color = .68, lin("80c44a")
    nt.links.new(ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    ground.materials.append(gm); obj(ground, c="land")
    path = lambda x: .25 * S(x * .28)
    xs = [-30 + i * .5 for i in range(121)]
    pm = bpy.data.meshes.new("path")
    pm.from_pydata([(x, path(x) + d, .012) for x in xs for d in (-.95, .95)], [],
                   [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(xs) - 1)])
    pm.materials.append(mat("dcb47c", .95)); obj(pm, c="land")
    for i in range(520):                                                      # pebbles
        x = rnd.uniform(-16, 16); d = rnd.uniform(.02, .06)
        ball(None, (x, path(x) + rnd.uniform(-1.05, 1.05), .012), (d * 1.3, d, d * .5),
             mat(rnd.choice(("c9a472", "efdcb4", "a88a66")), .8), "land", seg=8)
    tufts = []
    for n in range(3):                                                        # grass tuft prototypes
        col = bpy.data.collections.new(f"tuft{n}"); r = random.Random(60 + n)
        for i in range(11):
            a, l = r.uniform(0, 6.3), r.uniform(.04, .13)
            o = strand(None, [(.04 * C(a), .04 * S(a), 0), (.07 * C(a), .07 * S(a), l), (.15 * C(a), .15 * S(a), l * 1.5)],
                       .011, mat(("4f9e2f", "6dbb3c", "8fd04c")[n], .6), "land", res=4)
            coll("land").objects.unlink(o); col.objects.link(o)
        tufts.append(col)
    for i in range(1900):
        x, y = rnd.uniform(-13, 13), rnd.triangular(-8, 11, -1)
        if abs(y - path(x)) < 1.05: continue
        instance(rnd.choice(tufts), (x, y, 0), rnd.uniform(.7, 1.5), rnd.uniform(0, 6.3), "land")
    flowers = []
    for n, pc in enumerate(("ffffff", "ffd93a", "ff6fae", "a97bff", "ff8a3d")):
        col = bpy.data.collections.new(f"flower{n}")
        def add(o): coll("land").objects.unlink(o); col.objects.link(o)
        add(strand(None, [(0, 0, 0), (.015, 0, .11), (0, 0, .22)], .009, mat("3f8a2c", .7), "land", False, 4))
        for i in range(6):
            a = i * PI / 3
            add(ball(None, (.048 * C(a), .048 * S(a), .222), (.045, .028, .014), mat(pc, .5, sss=.1), "land", (0, -.25, a), seg=10))
        add(ball(None, (0, 0, .235), (.028, .028, .022), mat("ffb020", .6), "land", seg=10))
        flowers.append(col)
    for i in range(330):
        x, y = rnd.uniform(-11, 11), rnd.triangular(-6, 8, 1)
        if abs(y - path(x)) < 1.2: continue
        instance(rnd.choice(flowers), (x, y, 0), rnd.uniform(.8, 1.5), rnd.uniform(0, 6.3), "land")
    trees = [build_tree_collection(n) for n in range(3)]
    for i in range(70):                                                       # forest: behind the path, thicker to the right
        x, y = rnd.uniform(-7, 24), rnd.uniform(4.2, 17)
        instance(rnd.choice(trees), (x, y, 0), rnd.uniform(.8, 1.35), rnd.uniform(0, 6.3), "land")
    for x, y in ((-6.3, 3.4), (5.8, 3.3), (10.5, 2.8), (15, 3.6), (8.2, -2.0), (-9.5, 5)):
        instance(rnd.choice(trees), (x, y, 0), rnd.uniform(.85, 1.05), rnd.uniform(0, 6.3), "land")
    for x, wall, roof in ((-24, "ffd66b", "3f7fd0"), (-19.6, "ff9a76", "a8443c"), (-15.2, "8fd4f5", "c8463c"),
                          (-10.8, "c9a3f0", "4a5a9a"), (-6.6, "ffb3c7", "8a4fb0")):
        house(x, 7.6 + rnd.uniform(-.4, .4), wall, roof)
    for x in range(-22, -5, 4):                                               # street lamps and fence
        obj(lathe([(.09, 0), (.05, .2), (.045, 2.3), (.02, 2.35)], 12, "post"), None, (x + .5, 3.2, 0), c="land", m=mat("2a3040", .4, metal=.6))
        ball(None, (x + .5, 3.2, 2.5), (.2, .2, .22), mat("ffe9a8", .2, emit=1.2), "land")
    for i in range(90):
        obj(rbox((.11, .07, .62), .03), None, (-25 + i * .22, 4.3, .31), c="land", m=mat("fbf6ec", .6))
    for z in (.2, .46):
        obj(rbox((20, .05, .08), .01), None, (-15, 4.34, z), c="land", m=mat("fbf6ec", .6))
    for i in range(26):                                                       # mushrooms and rocks
        x, y = rnd.uniform(-2, 14), rnd.choice((rnd.uniform(1.4, 3.6), rnd.uniform(-3, -1.3)))
        h = rnd.uniform(.1, .22)
        if i % 2:
            obj(capsule(.045, .06, h), None, (x, y, h), c="land", m=mat("f4ecd8", .7))
            ball(None, (x, y, h + .02), (h * .8, h * .8, h * .45), mat("e8433c", .35, coat=.5), "land", seg=20)
            for j in range(4):
                a = j * 1.7
                ball(None, (x + h * .5 * C(a), y + h * .5 * S(a), h + .02 + h * .33), (h * .1,) * 3, mat("ffffff", .5), "land", seg=8)
        else:
            obj(blob([((0, 0, 0), (h * 1.6, h * 1.3, h)), ((h, 0, 0), (h, h, h * .7))], .04, 4, lumps=.03, lump_scale=5), None, (x, y, .04),
                c="land", m=mat("9a9ca8", .9))
    for x, y, r in ((-40, 60, 16), (-8, 70, 22), (30, 62, 17), (60, 55, 20)):  # far hills
        ball(None, (x, y, -r * .45), (r * 1.4, r * .7, r * .8), mat("6fae66", .9), "land", seg=64)

def cloud_mesh(seed):
    r = random.Random(seed)
    parts = [((0, 0, 0), (1.4, .8, .75))] + [((r.uniform(-1.7, 1.7), r.uniform(-.3, .3), r.uniform(-.15, .5)), (s, s * .8, s * .85))
             for s in [r.uniform(.4, .85) for _ in range(9)]]
    return blob(parts, .1, 6, "cloud")

def build_sky():
    r = random.Random(3)
    g = dict(clouds=[], puffs=[])
    cm = mat("ffffff", 1.0, emit=.28, name="cloud")
    meshes = [cloud_mesh(i) for i in range(4)]
    for i in range(34):
        x, y, z = r.uniform(-34, 40), r.uniform(12, 34), r.uniform(9.5, 27)
        g["clouds"].append((obj(meshes[i % 4], None, (x, y, z), (r.uniform(.7, 1.6),) * 3, c="clouds", m=cm), x, z))
    # the rainbow and the cloud banks it stands on live high above the town
    bow = []
    for i, h in enumerate(("ff3848", "ff8c1e", "ffd828", "34cc58", "2a9cff", "8a50ec")):
        rad = 6.0 - i * .42
        m = mat(h, .35, emit=.55, name=f"bow{i}")
        pts = [(-C(PI * j / 24) * rad, 0, S(PI * j / 24) * rad) for j in range(25)]
        o = strand(None, pts, .22, m, "bow", taper=False, res=12); o.location = (3, 9, 11.0)
        bow.append((m, lin(h)))
    for k in (-1, 1):
        obj(meshes[0], None, (3 + k * 5.1, 8.6, 11.0), (1.25,) * 3, c="bow", m=cm)
        obj(meshes[1], None, (3 + k * 6.3, 8.9, 10.7), (.9,) * 3, c="bow", m=cm)
    g["bow"] = bow
    return g

def star_mesh():
    bm = bmesh.new()
    vs = [bm.verts.new((C(i * PI / 4) * (1 if i % 2 == 0 else .25), 0, S(i * PI / 4) * (1 if i % 2 == 0 else .25))) for i in range(8)]
    f = bm.verts.new((0, -.2, 0)); b = bm.verts.new((0, .2, 0))
    for i in range(8):
        bm.faces.new((f, vs[i], vs[(i + 1) % 8])); bm.faces.new((b, vs[(i + 1) % 8], vs[i]))
    me = finish(bm, "star", False); me.materials.append(mat("fff2a8", .2, emit=4))
    return me

# ---------------------------------------------------------------- build everything
chloe, pip = build_chloe(), build_unicorn()
build_land()
sky = build_sky()
STARS = [obj(star_mesh(), None, (0, 0, -20), (.05,) * 3, c="fx") for _ in range(90)]
colstars = [mat(h, .2, emit=3, name="st" + h) for h in ("ff5a6a", "ffa83c", "ffe25a", "5ae07a", "5ac0ff", "b488ff", "ffffff")]
for i, o in enumerate(STARS):
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = colstars[i % 7]
HAIR = empty(None, (0, 0, -20), "fx")                                        # the keepsake hair in the last shot
strand(HAIR, [(0, 0, .3), (.09, -.02, .12), (-.06, 0, -.08), (.03, -.02, -.3)], .012, mat("ff3fae", .2, emit=.9))

world = bpy.data.worlds.new("w"); SC.world = world; world.use_nodes = True
nt = world.node_tree; bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); SKY = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], SKY.inputs[0])
nt.links.new(SKY.outputs[0], bg.inputs["Color"])
els = SKY.color_ramp.elements; els[0].position = .0; els[1].position = .5; els.new(.14)

def light(kind, energy, col, rot=(0, 0, 0), size=None):
    l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = col
    if kind == "SUN": l.angle = .09
    if size: l.size = size
    o = bpy.data.objects.new(kind, l); SC.collection.objects.link(o); o.rotation_euler = rot
    return o
SUN = light("SUN", 3.2, (1, .93, .82), (math.radians(46), 0, math.radians(-32)))
RIM = light("SUN", 2.2, (.75, .85, 1), (math.radians(-55), 0, math.radians(35)))
FILL = light("SUN", .55, (1, .9, .95), (math.radians(72), 0, math.radians(30)))

def mood(dusk, grey):
    d, dk = lambda a, b: tuple(lerp(x, y, dusk) for x, y in zip(a, b)), None
    els[0].color = d(lin("cdeaff"), lin("ffc58a")); els[1].color = d(lin("86c4f8"), lin("f58cb0")); els[2].color = d(lin("2f78dc"), lin("5a4ab0"))
    bg.inputs["Strength"].default_value = lerp(.82, .72, dusk)
    SUN.data.color = d((1, .93, .82), (1, .62, .36)); SUN.data.energy = lerp(3.2, 2.8, dusk)
    for m, col in sky["bow"]:
        lum = (col[0] * .3 + col[1] * .59 + col[2] * .11)
        pale = tuple(lerp(c, lerp(lum, .5, .6), grey) for c in col[:3]) + (1,)
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = pale; b.inputs["Emission Color"].default_value = pale
        b.inputs["Emission Strength"].default_value = lerp(.55, .12, grey)

cam = bpy.data.cameras.new("c"); CAM = bpy.data.objects.new("cam", cam); SC.collection.objects.link(CAM); SC.camera = CAM
cam.sensor_fit = "VERTICAL"; cam.sensor_height = 32; cam.dof.use_dof = True

def show(name, on):
    coll(name).hide_render = not on

# ---------------------------------------------------------------- posing
def pose_chloe(t, pos, yaw, walk=0.0, sit=0.0, arms=None, expr="smile", blink=None, head=(0, 0, 0), look=0.0, gait=None):
    g = chloe; ph = t * 8.5 if gait is None else gait
    g["root"].location = Vector(pos) + Vector((0, 0, abs(S(ph)) * .045 * walk))
    g["root"].rotation_euler = (0, 0, yaw)
    for k in (-1, 1):
        sw = .55 * walk * k * S(ph)
        g[f"hip{k}"].rotation_euler = (sw * -1 - sit * 1.35, -k * sit * .95, 0)
        g[f"knee{k}"].rotation_euler = (max(0, k * C(ph)) * .9 * walk + sit * 1.15, k * sit * .65, 0)
        fw, out = arms[k] if arms else (-walk * .55 * k * S(ph), .22)
        g[f"sh{k}"].rotation_euler = (-fw, -k * out, 0)
        g[f"el{k}"].rotation_euler = (-.35 - .25 * walk, 0, 0)
    br = .012 * S(t * 2.6)
    g["torso"].scale = (1 + br * .4, 1 + br * .4, 1 + br)
    g["torso"].rotation_euler = (.05 * walk, .03 * S(ph) * walk, 0)
    g["head"].rotation_euler = (head[0] + .025 * S(t * 1.9), head[1] + .04 * S(t * 1.1), head[2] + .05 * S(t * .8))
    for k in (-1, 1):
        g[f"pig{k}"].rotation_euler = (.14 * S(t * 2.3) * .4 + .25 * walk * S(ph - 1), -k * (.1 * abs(S(ph)) * walk + .04 * S(t * 3 + k) + sit * .12 * S(t * 7)), 0)
    shut = blink if blink is not None else ((t + .4) % 3.3) < .13
    wink = expr == "giggle"
    for k in (-1, 1):
        closed = shut or wink
        g[f"eye{k}"].scale = (1, 1, 1) if not closed else (.001, .001, .001)
        g[f"shut{k}"].hide_render = not closed
        g[f"shut{k}"].scale = (1, 1, 1)
        g[f"iris{k}"].location.x = -k * .008 + look * .035
        g[f"brow{k}"].location.z = .71 + {"wow": .06, "sad": .01, "brave": -.01}.get(expr, .0)
        g[f"brow{k}"].rotation_euler = (0, k * {"sad": -.35, "brave": .28}.get(expr, -.05), 0)
    talk = speaking(t, "C")
    open_ = max({"wow": 1.05, "giggle": .75 + .15 * S(t * 18), "joy": .8}.get(expr, 0), talk)
    g["mouth"].scale = (1 if expr != "wow" else .75, 1, max(open_, .001)) if open_ > .08 else (.001,) * 3
    g["smile"].hide_render = open_ > .08

def pose_pip(t, pos, yaw, walk=0.0, fly=0.0, neck=.25, head=0.0, tilt=0.0, pitch=0.0, sad=0.0, shut=False, lick=None):
    g = pip; ph = t * 7.5
    g["root"].location = Vector(pos) + Vector((0, 0, abs(S(ph)) * .04 * walk))
    g["root"].rotation_euler = (pitch, 0, yaw)
    for i in range(4):
        front = i < 2
        off = 0 if i in (0, 3) else PI
        sw = .45 * walk * S(ph + off)
        tuck = fly * ((-.95 if front else .8) + .2 * S(t * 4.5 + i))
        g[f"hip{i}"].rotation_euler = (sw + tuck, 0, 0)
        g[f"knee{i}"].rotation_euler = (max(0, C(ph + off)) * .8 * walk + fly * (1.6 if front else .7), 0, 0)
    g["neck"].rotation_euler = (neck + .03 * S(t * 1.7) + .06 * S(ph * 2) * walk, 0, 0)
    g["head"].rotation_euler = (head - neck * .6 + sad * .25, tilt + .04 * S(t * 1.2), 0)
    g["tail"].rotation_euler = (.1 * S(t * 3) + .55 * fly, 0, .28 * S(t * 2.3) * (1 - sad))
    for k in (-1, 1):
        g[f"ear{k}"].rotation_euler = (-.1 - sad * .9, k * (.35 + sad * .7) + (.25 if (t + k) % 4.1 < .12 else 0), 0)
        closed = shut or (t % 2.9) < .13
        g[f"eye{k}"].scale = (.001,) * 3 if closed else (1, 1, 1)
        g[f"shut{k}"].hide_render = not closed
    o = speaking(t, "U")
    g["jaw"].scale = (1, 1, max(o, .001)) if o > .05 else (.001,) * 3
    wind = fly + walk * .3
    for ob, i, base in g["mane"]:
        sp = ob.data.splines[0].bezier_points
        wv = S(t * (3.2 + 4 * fly) + i * .37)
        for j in (1, 2):
            off = Vector((.025 * wv * j, .03 * S(t * 2.4 + i) * j + .17 * wind * j, .14 * wind * j + .02 * wv * j * (1 + fly)))
            sp[j].co = base[j] + off
    for ob, ph0, s in g["glit"]:
        k = max(0, S(t * 6 + ph0 * 3)) ** 6
        ob.scale = (s * k + .0001,) * 3

def seat():
    bpy.context.view_layer.update()
    return pip["body"].matrix_world @ Vector((0, .02, .4))

def ride(t, pos, yaw, pitch=0.0, fly=1.0, cheer=0.0, walk=0.0, expr="joy"):
    pose_pip(t, pos, yaw, walk=walk, fly=fly, neck=.2, head=.05, pitch=pitch)
    p = seat(); m = pip["root"].matrix_world.to_3x3()
    arms = {k: (lerp(1.05, 2.7, cheer), lerp(.0, .55, cheer)) for k in (-1, 1)}
    pose_chloe(t, p - m @ Vector((0, 0, .6)), yaw, sit=1.0, arms=arms, expr=expr, head=(-pitch * .4, 0, 0))
    chloe["root"].rotation_euler = m.to_euler()

def stars(t, emit=None):
    for o in STARS: o.location = (0, 0, -20)
    if emit:
        for i, o in enumerate(STARS):
            p = emit(i, random.Random(i))
            if p:
                o.location, o.scale = p[0], (p[1] * (.6 + .4 * abs(S(t * 7 + i))),) * 3
                o.rotation_euler = (0, t * 2 + i, 0)

def camera(eye, target, lens=55, f=1.6, focus=None, shake=0.0, t=0.0):
    eye, target = Vector(eye), Vector(target)
    eye += Vector((S(t * 1.3) * .025 + shake * S(t * 41), 0, S(t * 1.9) * .018 + shake * S(t * 53)))
    CAM.location = eye
    CAM.rotation_euler = (target - eye).to_track_quat("-Z", "Y").to_euler()
    cam.lens = lens
    cam.dof.focus_distance = (Vector(focus if focus is not None else target) - eye).length
    cam.dof.aperture_fstop = f

FRONT, RIGHT, LEFT = 0.0, PI / 2, -PI / 2       # yaw: models face -Y (towards the camera)
# pip faces left (towards Chloe) with yaw=LEFT; chloe faces right with yaw=RIGHT
def turned(base, toward): return base * toward

# ---------------------------------------------------------------- scenes
def sc_walk(t, u, p, d):
    x = lerp(-17.5, -13.6, p)
    pose_chloe(t, (x, 0, 0), .9, walk=1, expr="smile", look=.3)
    pose_pip(t, (60, 0, 0), LEFT)
    if p < .45:
        k = ease(p / .45)
        camera((x - 1.5 + 2.0 * k, -11.5 + 2.5 * k, 3.6 - 1.3 * k), (x, 1.0, 1.8 - .5 * k), 45, 2.4, (x, 0, 1.6), t=t)
    else:
        camera((x + 2.6, -5.0, 1.75), (x + .2, 0, 1.35), 62, 1.4, t=t)

def trail_stars(t, x0, x1):
    def f(i, r):
        if i >= 60: return None
        x = lerp(x0, x1, i / 59) + r.uniform(-.2, .2)
        return ((x, r.uniform(-.35, .35) + .25 * S(x * .28), .1 + .12 * abs(S(t * 2 + i))), .03 + .045 * max(0, S(t * 4 + i * 1.3)))
    stars(t, f)

def sc_trail(t, u, p, d):
    stop = ease(p / .35)
    x = lerp(-6.4, -5.3, stop) if p < .55 else lerp(-5.3, -3.2, ease((p - .55) / .45) )
    looking = .35 <= p < .55
    pose_chloe(t, (x, 0, 0), .5 if looking else 1.15, walk=0 if looking else 1, expr="wow" if looking else "smile",
               head=(.22, 0, 0) if looking else (.12, 0, 0), arms={-1: (.1, .2), 1: (1.25, .15)} if looking else None)
    pose_pip(t, (60, 0, 0), LEFT)
    trail_stars(t, -5.0, 4.0)
    if p < .35: camera((-7.4, -4.6, 3.4), (-4.4, 0, .5), 50, 1.8, t=t)
    elif looking: camera((x + .8, -3.6, 1.5), (x, 0, 1.35), 70, 1.1, t=t)
    else: camera((x - 3.6, -3.8, 2.2), (x + 1.0, 0, 1.0), 50, 1.6, (x, 0, 1.2), t=t)

def sc_deep(t, u, p, d):
    x = lerp(-2.0, 2.2, p)
    pose_chloe(t, (x, 0, 0), 1.0, walk=1, expr="smile", look=.6 * S(t * 1.5), head=(0, 0, .3 * S(t * 1.2)))
    pose_pip(t, (60, 0, 0), LEFT)
    trail_stars(t, x + .9, x + 6)
    if p < .5: camera((x + 4.6, -2.6, .75), (x - .2, 0, 1.45), 55, 1.3, t=t)
    else: camera((x - 1.0 + p, -8.6, 2.7), (x + .6, 0, 1.6), 55, 1.8, (x, 0, 1.4), t=t)

def sc_peek(t, u, p, d):
    pose_chloe(t, (2.4, 0, 0), lerp(.3, 1.35, ease(p / .3)), expr="wow" if p > .5 else "smile",
               arms={-1: (.5, .15), 1: (.5, .15)} if p > .4 else None, look=.8)
    k = ease((p - .45) / .4)
    pose_pip(t, (lerp(8.6, 7.6, k), lerp(5.2, 3.4, k), 0), -.45, neck=.1, tilt=.3 * S(t * 2), head=-.05, walk=.4 if .45 < p < .85 else 0)
    stars(t, lambda i, r: ((6.6 + r.uniform(-1.2, 1.2), r.uniform(1.8, 3.6), r.uniform(.3, 2.6)), .02 + .05 * max(0, S(t * 5 + i))) if i < 26 else None)
    if p < .45: camera((1.0 + p, -4.2, 1.7), (2.6, 0, 1.4), 72, 1.1, t=t)
    elif p < .72: camera((2.0, -3.4, 2.4), (7.6, 4.2, 1.8), 70, 1.0, t=t)
    else: camera((-.4, -4.8, 2.2), (5.0, 1.6, 1.4), 45, 1.6, (2.4, 0, 1.4), t=t)

def sc_arrive(t, u, p, d):
    k = ease(p / .7)
    pose_chloe(t, (2.4, 0, 0), 1.2, expr="wow", look=.8, arms={-1: (.35, .3), 1: (.35, .3)})
    pos = vlerp((7.6, 3.4, 0), (4.6, .1, 0), k)
    pose_pip(t, pos, lerp(-.5, -1.0, k), walk=1 if p < .7 else 0, neck=lerp(.1, -.05, k), head=.05)
    stars(t, lambda i, r: ((pos.x + r.uniform(-1.3, 1.3), pos.y + r.uniform(-1, 1), r.uniform(.1, 3.2)), (.02 + .05 * max(0, S(t * 6 + i))) * (1 - p * .7)) if i < 45 else None)
    if p < .42: camera((pos.x - 1.6, pos.y - 4.0, .7), (pos.x, pos.y, 1.75), 55, 1.3, t=t)
    elif p < .7: camera((pos.x - 2.6, pos.y - 2.4, 2.3), (pos.x - .3, pos.y - .2, 2.15), 75, 1.1, t=t)
    else: camera((2.6, -8.4, 2.4), (3.5, 0, 1.55), 55, 1.8, t=t)

def sc_see(t, u, p, d):
    pose_chloe(t, (2.4, 0, 0), .55, expr="wow" if p < .6 else "joy", look=.6, arms={-1: (1.3, -.1), 1: (1.3, -.1)}, head=(-.06, 0, 0))
    pose_pip(t, (4.6, .1, 0), -1.0, neck=0)
    camera((3.0, -3.7 + .5 * p, 1.75), (2.4, 0, 1.62), 80, 1.0, t=t)

def sc_greet(t, u, p, d):
    pose_chloe(t, (2.4, 0, 0), 1.05, expr="joy" if p > .5 else "smile", look=.5, head=(-.08, 0, 0))
    bow = S(clamp(p / .45) * PI)
    pose_pip(t, (4.5, .1, 0), -1.0, neck=.15 + .75 * bow, head=.1, tilt=.12 * ease((p - .5) / .3))
    stars(t)
    if p < .45: camera((1.4, -7.6, 2.3), (3.5, 0, 1.55), 55, 1.8, t=t)
    else: camera((1.9 + .3 * p, -3.6, 2.15), (4.0, -.1, 2.25), 72, 1.1, t=t)

def sc_lick(t, u, p, d):
    lean = ease(p / .16)
    licking = .16 < p < .72
    stroke = .5 + .5 * S(t * 11)
    pose_chloe(t, (2.75, 0, 0), .75, expr="giggle" if licking else "joy", head=(0, -.16 if licking else 0, 0),
               arms={-1: (.9, .25), 1: (.9, .25)} if licking else {-1: (.3, .25), 1: (.3, .25)})
    pose_pip(t, (4.5, .02, 0), -1.22, neck=lerp(.15, .98, lean), head=.16 + (.12 * stroke if licking else 0), shut=licking)
    if licking:
        bpy.context.view_layer.update()
        tip = chloe["head"].matrix_world @ Vector((.33, -.37, .3 + .2 * stroke))
        start = pip["head"].matrix_world @ Vector((0, -.6, -.17))
        set_tongue(start, tip)
    stars(t, lambda i, r: ((3.2 + r.uniform(-.8, .8), r.uniform(-.6, .4), 1.6 + ((t * .8 + r.random()) % 1.4)), .05) if licking and i < 14 else None)
    if p < .7: camera((2.0, -5.2, 2.05), (3.35, 0, 1.75), 68, 1.3, t=t)
    else: camera((3.6, -3.4, 1.9), (2.75, 0, 1.8), 80, 1.1, t=t)

def sc_sad(t, u, p, d):
    pose_chloe(t, (2.4, 0, 0), .8, expr="sad", look=.5, head=(.02 + .1 * ease(p), 0, 0))
    up = 1 - ease((p - .3) / .2)
    pose_pip(t, (4.5, .1, 0), -1.0, neck=lerp(.55, -.15, up), head=lerp(.3, -.35, up), sad=ease((p - .25) / .25))
    stars(t)
    if p < .28: camera((2.6, -6.4, 1.2), (4.2, 0, 2.3), 55, 1.8, t=t)
    elif p < .42: camera((0, -9, 1.6), (2, 8, 6.5), 35, 4, t=t)
    else: camera((2.3, -3.8 + .4 * p, 2.0), (4.0, -.1, 2.05), 75, 1.1, t=t)

def sc_believe(t, u, p, d):
    pose_chloe(t, (2.55, 0, 0), .5 + .5 * ease(p), expr="brave", look=.3, arms={-1: (.2, .25), 1: (1.5, .5 + .2 * ease(p))}, head=(-.08, 0, 0))
    pose_pip(t, (4.5, .1, 0), -1.0, neck=lerp(.5, .1, ease((p - .3) / .5)), sad=1 - ease((p - .4) / .4))
    if p < .6: camera((3.4, -3.8, 1.55), (2.55, 0, 1.6), 78, 1.0, t=t)
    else: camera((1.5, -7.0, 2.0), (3.5, 0, 1.6), 55, 1.8, t=t)

def sc_mount(t, u, p, d):
    pose_pip(t, (4.3, 0, 0), -1.05, neck=.2 + .2 * S(clamp(p / .2) * PI))
    k = ease((p - .15) / .4)
    if k < 1:
        target = seat() - Vector((0, 0, .6))
        pos = vlerp((2.3, -.5, 0), target, k) + Vector((0, 0, S(PI * k) * 1.05))
        pose_chloe(t, pos, lerp(.9, -1.05, ease((k - .25) / .6)), sit=ease((k - .5) / .5), expr="joy",
                   arms={-1: (lerp(.4, 1.2, k), .9 * S(PI * k) + .1), 1: (lerp(.4, 1.2, k), .9 * S(PI * k) + .1)})
    else:
        step = ease((p - .72) / .28)
        ride(t, (4.3 - 1.3 * step, -.0, 0), -1.05, fly=0, walk=1 if p > .72 else 0, expr="joy")
    stars(t)
    if p < .58: camera((1.0, -8.0, 2.7), (3.4, 0, 1.75), 55, 1.8, t=t)
    else: camera((pip["root"].location.x - 2.2, -4.6, 2.3), (pip["root"].location.x - .3, 0, 2.05), 62, 1.3, t=t)

def rainbow_trail(t, x, y, z, dx, dz=0.0, n=60):
    def f(i, r):
        if i >= n: return None
        q = (t * .9 + r.random()) % 1
        return ((x - dx * (.5 + q * 2.8) + r.uniform(-.25, .25), y + r.uniform(-.3, .3), z + .9 - dz * q * 2.2 + r.uniform(-.45, .45)), .09 * (1 - q) + .012)
    stars(t, f)

def sc_float(t, u, p, d):
    k = ease(p)
    x, z = lerp(3.0, -6.0, k), k * 8.6
    ride(t, (x, 0, z), -1.15, pitch=-.28 * S(PI * clamp(p * 1.1)), fly=ease(p / .15), cheer=ease((p - .55) / .2) * (1 if p < .8 else 0))
    rainbow_trail(t, x, 0, z, -1, .8)
    if p < .3: camera((x - 1.0, -6.6, 1.2), (x, 0, z + 1.9), 45, 2.0, (x, 0, z + 1.6), t=t)
    elif p < .68: camera((x + 3.0, -6.0, z + 4.2), (x - .3, .6, z + .9), 40, 2.0, (x, 0, z + 1.6), t=t)
    else: camera((x - 4.6, -5.4, z + 1.4), (x, 0, z + 1.6), 55, 1.6, t=t)

def sc_clouds(t, u, p, d):
    x = lerp(-9, -5.2, p); z = 11.0 + .25 * S(t * 2.4)
    ride(t, (x, 5.5, z), 1.15, fly=1, expr="wow" if p > .4 else "joy")
    rainbow_trail(t, x, 5.5, z, 1, 0, 34)
    if p < .5: camera((x - 1.0, -2.6, z + 1.9), (x + .4, 5.5, z + 1.5), 60, 1.6, t=t)
    else: camera((-1.5, -13, 13.0), (-.2, 8, 13.4), 38, 3.5, t=t)

def sc_grey(t, u, p, d):
    z = 11.3 + .2 * S(t * 2.4)
    ride(t, (-5.0, 7.2, z), 1.2, fly=.75, expr="brave")
    stars(t)
    if p < .7: camera((-2.3, 3.0, z + 1.9), (-4.9, 7.2, z + 1.75), 65, 1.2, t=t)
    else: camera((-9.0, 5.4, z + 2.3), (1.0, 9.2, z + 2.1), 40, 3, (-5, 7.2, z + 1.6), t=t)

def sc_leap(t, u, p, d):
    k = ease(clamp(p / .92) * .7 + .3 * clamp(p / .92))
    x = lerp(-5.0, 11.2, k); z = lerp(11.3, 12.0, k) + S(PI * k) * 6.0
    pitch = lerp(-.55, .55, k)
    ride(t, (x, 8.4, z), PI / 2, pitch=pitch, fly=1, cheer=ease((p - .35) / .12) * (1 - ease((p - .8) / .15)))
    burst = ease((p - .48) / .2)
    def f(i, r):
        if i < 45 and p > .48:
            a = PI * r.random(); rad = 3.8 + 2.4 * r.random() + (p - .48) * 7
            return ((3 - C(a) * rad, 8.6 + r.uniform(-1, .2), 11 + S(a) * rad), .16 * max(0, 1 - (p - .48) * 1.7) + .02)
        if i >= 45:
            q = (i - 45) / 45
            kk = k - q * .2
            if kk <= 0: return None
            return ((lerp(-5.0, 11.2, kk) - .9, 8.5, lerp(11.3, 12, kk) + S(PI * kk) * 6 + .8 + .25 * S(i * 3 + t * 6)), .13 * (1 - q) + .02)
    stars(t, f)
    if .36 < p < .52: camera((x + 2.8, 2.6, z + .6), (x, 8.4, z + 1.5), 55, 1.4, t=t)
    else: camera((3 + (x - 3) * .2, -13.5 + 1.5 * burst, 14.4), (3 + (x - 3) * .3, 8.6, 15.2), 36, 4.5, t=t)

def sc_cheer(t, u, p, d):
    z = 13.2 + .3 * S(t * 2.6)
    ride(t, (10.5, 6.0, z), .55, fly=1, cheer=1, expr="giggle" if p > .5 else "joy")
    stars(t, lambda i, r: ((10.5 + r.uniform(-3, 3), 6 + r.uniform(-1.5, 1.5), z + 3.5 - ((t * 1.2 + r.random() * 5) % 4.5)), .07) if i < 60 else None)
    camera((11.4 - .8 * p, .2 + .5 * p, z + 2.3), (10.4, 6, z + 1.85), 62, 1.6, t=t)

def sc_home(t, u, p, d):
    if p < .42:
        k = ease(p / .42)
        x, z = lerp(-7, -12.4, k), lerp(7.5, 0, k)
        ride(t, (x, -0.1, z), -1.15, pitch=.22 * S(PI * k), fly=1 - ease((p - .34) / .08), expr="joy")
        rainbow_trail(t, x, 0, z, -1, -.6, 30)
        camera((-14.8, -9.5, 3.4), (lerp(-10, -12.4, k), 0, lerp(5, 1.8, k)), 42, 2.6, (x, 0, z + 1.5), t=t)
    elif p < .72:
        stroke = .5 + .5 * S(t * 11)
        pose_chloe(t, (-14.15, 0, 0), .75, expr="giggle", head=(0, -.16, 0), arms={-1: (.9, .25), 1: (.9, .25)})
        pose_pip(t, (-12.4, .02, 0), -1.22, neck=.98, head=.16 + .12 * stroke, shut=True)
        bpy.context.view_layer.update()
        set_tongue(pip["head"].matrix_world @ Vector((0, -.6, -.17)), chloe["head"].matrix_world @ Vector((.33, -.37, .3 + .2 * stroke)))
        stars(t)
        camera((-14.7, -5.0, 2.05), (-13.5, 0, 1.75), 68, 1.3, t=t)
    else:
        k = ease((p - .72) / .28)
        x, z = -12.4 + 5 * k, k * 8
        pose_chloe(t, (-14.15, 0, 0), lerp(1.2, 1.9, k), expr="smile", head=(-.3 * k, 0, 0), arms={-1: (.1, .2), 1: (.2, 2.5 + .3 * S(t * 9))})
        pose_pip(t, (x, 2 * k, z), 1.2, fly=ease(k * 3), pitch=-.3, neck=.2)
        rainbow_trail(t, x, 2 * k, z, 1, .7, 30)
        camera((-16.6, -6.5, 1.5), (-12.8 + 1.5 * k, 0, 1.9 + 2 * k), 45, 2.2, (-14.1, 0, 1.6), t=t)

def sc_end(t, u, p, d):
    x = -14.15
    hold = {-1: (.15, .2), 1: (1.9, -.25)}
    pose_chloe(t, (x, 0, 0), .15, expr="joy" if p > .55 else "smile", arms=hold, head=(.08, -.08, 0), look=.5 * (1 - ease((p - .5) / .2)))
    pose_pip(t, (60, 0, 0), LEFT)
    bpy.context.view_layer.update()
    hand = chloe["el1"].matrix_world @ Vector((0, 0, -.34))
    HAIR.location = hand + Vector((0, -.09, -.02)); HAIR.rotation_euler = (0, .12 * S(t * 2), 0)
    stars(t, lambda i, r: ((hand.x + r.uniform(-.25, .25), hand.y - .15, hand.z + r.uniform(-.4, .3)), .045 * max(0, S(t * 6 + i * 2)) + .002) if i < 9 else None)
    k = ease((p - .1) / .8)
    camera((x + .5 - .4 * k, -3.5 - 3.2 * k, 1.75 + .9 * k), (x + .12, 0, 1.65 + .5 * k), lerp(75, 50, k), 1.2, (x, -.35, 1.75), t=t)

TONGUE = None
def set_tongue(a, b):
    global TONGUE
    if TONGUE is None:
        TONGUE = ball(None, (0, 0, -20), (.1, .1, .1), mat("ff5d8f", .25, sss=.3, coat=.5), "fx")
    dv = b - a
    TONGUE.location = (a + b) / 2
    TONGUE.rotation_euler = dv.to_track_quat("Y", "Z").to_euler()
    TONGUE.scale = (.1, dv.length / 2 + .05, .038)

FUNCS = {n[3:]: f for n, f in list(globals().items()) if n.startswith("sc_")}
SKYSCENES = {"float", "clouds", "grey", "leap", "cheer", "home"}

def set_frame(t):
    for name, start, dur in SCENES:
        if t < start + dur: break
    u = t - start; p = clamp(u / dur)
    HAIR.location = (0, 0, -20)
    if TONGUE: TONGUE.location = (0, 0, -20)
    high = name in ("clouds", "grey", "leap", "cheer")
    show("land", not high)
    show("clouds", name in SKYSCENES)
    show("bow", name in ("clouds", "grey", "leap", "cheer", "sad") and not (name == "sad"))
    dusk = 1.0 if name in ("home", "end") else (ease(p) * .25 if name == "cheer" else 0)
    grey = 1.0 if name in ("clouds", "grey") else (1 - ease((p - .45) / .2) if name == "leap" else 0)
    mood(dusk, grey)
    stars(t)
    FUNCS[name](t, u, p, dur)
    for ob, x, z in sky["clouds"]:
        ob.location.x = x + t * .12

# ---------------------------------------------------------------- render
def setup(size=1.0, spp=24):
    SC.render.engine = "CYCLES"
    cy = SC.cycles
    cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
    cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 2
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 4
    r = SC.render
    r.resolution_x, r.resolution_y = int(1080 * size), int(1920 * size)
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    SC.view_settings.view_transform = "Standard"
    SC.view_settings.exposure = -.12

def render(t, path):
    set_frame(t)
    SC.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)

if __name__ == "__main__":
    args = sys.argv[1:]
    def opt(name, default):
        if name in args:
            i = args.index(name); v = float(args[i + 1]); del args[i:i + 2]; return v
        return default
    size, spp = opt("--size", 1.0), int(opt("--spp", 24))
    setup(size, spp)
    os.makedirs("out", exist_ok=True)
    frames = int(round(LENGTH * FPS))
    if args[0] == "stills":
        for a in args[1:]:
            render(float(a), f"out/still_{float(a):05.1f}.png")
    elif args[0] == "info":
        print("length", LENGTH); [print(f"{n:8s} {s:6.2f} {d:5.2f}") for n, s, d in SCENES]
    else:
        n, i = int(args[1]), int(args[2])
        for f_ in range(frames):                      # interleaved, so every job gets a fair mix of shots
            if f_ % n == i:
                render(f_ / FPS, f"out/f{f_:05d}.png")
