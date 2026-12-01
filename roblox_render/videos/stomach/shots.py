"""stomach / "Our town sits inside a stomach, and every night the floor gets wetter..."
Eli (12) and his sister Leah live in a bone town inside a giant bottle-shaped stomach. The tide is the beast gagging.
69 s vertical short, 66 shots keyed to script word indices (audio/words.json)."""
from shotkit import *
from rbx import story
from rbx.story import *
from rbx.core import _MATS, _obj, _smooth
import math, random, bmesh
from mathutils import Vector

V = Video(__file__)
story.bind(V)

# ================================================================== geometry of the stomach
# (z, radius) profile of the bottle: floor, straight silo wall, dome, neck, closed top with the crack of light
PROFILE = [(0, 56.0), (8, 56.6), (40, 57.5), (80, 56.0), (90, 51.5), (100, 44.0), (110, 35.0), (120, 25.0),
           (130, 16.0), (140, 11.5), (155, 9.5), (175, 8.0), (195, 7.0), (204, 5.5), (209, 2.5), (211, 0.6)]
CRACK_Z = 207.0
WALL_Z = 78.0                   # straight part of the wall (rope country)

MOODS = {
    "night": dict(world=(0.05, 0.012, 0.025), sun=(1.0, 0.50, 0.46), sun_s=1.5, fill=(1.0, 0.55, 0.6), fill_e=40000,
                  glow=450, beam=(1.0, 0.86, 0.6), beam_e=2.2e6),
    "dusk": dict(world=(0.06, 0.02, 0.03), sun=(1.0, 0.55, 0.32), sun_s=1.8, fill=(1.0, 0.5, 0.4), fill_e=36000,
                 glow=400, beam=(1.0, 0.6, 0.3), beam_e=1.6e6),
    "dawn": dict(world=(0.09, 0.04, 0.04), sun=(1.0, 0.8, 0.55), sun_s=2.4, fill=(1.0, 0.72, 0.62), fill_e=50000,
                 glow=350, beam=(1.0, 0.9, 0.62), beam_e=4.0e6),
    "alarm": dict(world=(0.08, 0.005, 0.01), sun=(1.0, 0.18, 0.14), sun_s=2.0, fill=(1.0, 0.2, 0.2), fill_e=40000,
                  glow=450, beam=(1.0, 0.45, 0.25), beam_e=1.4e6),
    "cold": dict(world=(0.03, 0.04, 0.07), sun=(0.55, 0.65, 1.0), sun_s=1.1, fill=(0.6, 0.7, 1.0), fill_e=30000,
                 glow=500, beam=(0.8, 0.9, 1.0), beam_e=1.5e6),
}


def M(c, r=0.5, **kw):
    return mat("m" + c + str(r), hexc(c), r, **kw)


def emitm(c, s=3.0):
    return mat("e" + c + str(s), hexc(c), 0.4, emit=hexc(c), estr=s)


def up(p, z):
    return (p[0], p[1], p[2] + z)


def wall_r(z):
    for (z0, r0), (z1, r1) in zip(PROFILE, PROFILE[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return PROFILE[-1][1]


def wall_pt(theta, z, inset=1.5):
    r = wall_r(z) - inset
    a = math.radians(theta)
    return (r * math.cos(a), r * math.sin(a), z)


# ================================================================== materials
def flesh(name, c1, c2, scale=0.6, rough=0.3, bump=0.8, emit=0.15, folds=False):
    if name in _MATS:
        return _MATS[name]
    m = D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["Object"], mp.inputs[0])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 7.0
    nz.inputs["Roughness"].default_value = 0.6
    L.new(mp.outputs[0], nz.inputs[0])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (*hexc(c1), 1)
    cr.color_ramp.elements[1].color = (*hexc(c2), 1)
    cr.color_ramp.elements[0].position = 0.28
    cr.color_ramp.elements[1].position = 0.72
    L.new(nz.outputs["Fac"], cr.inputs[0])
    L.new(cr.outputs[0], b.inputs["Base Color"])
    try:
        L.new(cr.outputs[0], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    except Exception as e:
        print("emit", e)
    height = nz.outputs["Fac"]
    if folds:
        wv = N.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        wv.bands_direction = "Z"
        wv.inputs["Scale"].default_value = 0.5
        wv.inputs["Distortion"].default_value = 4.0
        L.new(tc.outputs["Object"], wv.inputs[0])
        add = N.new("ShaderNodeMath")
        add.operation = "ADD"
        L.new(nz.outputs["Fac"], add.inputs[0])
        L.new(wv.outputs["Fac"], add.inputs[1])
        height = add.outputs[0]
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    L.new(height, bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Coat Weight"].default_value = 0.5
        b.inputs["Coat Roughness"].default_value = 0.1
    except Exception:
        pass
    m.diffuse_color = (*hexc(c2), 1)
    _MATS[name] = m
    return m


def tide_mat():
    m = mat("tide", hexc("#2f8f2a"), 0.12, emit=hexc("#3fae20"), estr=0.28, alpha=0.62)
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.name = "TideMap"
    mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)
    L.new(tc.outputs["Object"], mp.inputs[0])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 4.0
    L.new(mp.outputs[0], nz.inputs[0])
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.35
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def tide_flow(m, t0, t1, speed=2.5):
    """Scroll the ripple noise so the surface is never still."""
    try:
        mp = m.node_tree.nodes["TideMap"]
        mp.inputs["Location"].default_value = (0, 0, 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=F(t0))
        mp.inputs["Location"].default_value = (speed * (t1 - t0), speed * 0.6 * (t1 - t0), speed * 0.9 * (t1 - t0))
        mp.inputs["Location"].keyframe_insert("default_value", frame=F(t1))
    except Exception as e:
        print("tide_flow", e)


# ================================================================== modelling helpers
def lathe(name, profile, seg, m):
    me = D.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for z, r in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z))
                      for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k]))
    bm.to_mesh(me)
    bm.free()
    ob = _obj(name, me, None, (0, 0, 0), (0, 0, 0), None)
    me.materials.append(m)
    _smooth(me)
    return ob


def band(name, r, h, loc, m, seg=48):
    """Open tube (no caps) along Z: for echo rings."""
    me = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=seg, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me)
    bm.free()
    ob = _obj(name, me, None, loc, (0, 0, 0), None)
    me.materials.append(m)
    return ob


def bone_seg(name, p, q, r, m, coll, knob=True):
    p, q = Vector(p), Vector(q)
    d = q - p
    ob = cyl(name, r, d.length, tuple((p + q) / 2), m, verts=12, coll=coll)
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    if knob:
        sphere(name + "_k", r * 1.18, tuple(q), m, coll=coll, seg=10)
    return ob


def rib_src():
    src = D.collections.new("RIB")
    Mb = M("#efe3c8", 0.5)
    zs = list(range(0, 121, 10))
    pts = [(wall_r(z) - 1.7, 0.0, float(z)) for z in zs]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        bone_seg(f"rib{i}", p, q, 1.5 - 0.7 * zs[i] / 120.0, Mb, src)
    sphere("rib_foot", 2.0, (pts[0][0], 0, 0.6), Mb, (1, 1, 0.6), coll=src, seg=12)
    return src


def house_src():
    src = D.collections.new("HOUSE")
    Mb, Mr, Mk = M("#e9ddc4", 0.55), M("#cdbf9c", 0.6), M("#f4ecd8", 0.5)
    box("h_body", (8, 7, 5), (0, 0, 2.5), Mb, 0.2, coll=src)
    for sy, rx in ((-1, 32), (1, -32)):
        box(f"h_roof{sy}", (9.2, 4.8, 0.55), (0, sy * 1.95, 6.35), Mr, 0.1, rot=(rx, 0, 0), coll=src)
    cyl("h_ridge", 0.45, 9.8, (0, 0, 7.7), Mk, verts=12, rot=(0, 90, 0), coll=src)
    for sx in (-1, 1):
        sphere(f"h_rk{sx}", 0.8, (sx * 4.9, 0, 7.7), Mk, coll=src, seg=10)
        for sy in (-1, 1):
            sphere(f"h_ck{sx}{sy}", 0.65, (sx * 4.0, sy * 3.5, 5.0), Mk, coll=src, seg=10)
    box("h_door", (1.7, 0.25, 3.0), (0, -3.55, 1.5), M("#3a1f1f", 0.7), 0.05, coll=src)
    for sx in (-1, 1):
        cyl(f"h_df{sx}", 0.22, 3.4, (sx * 1.1, -3.7, 1.7), Mk, verts=10, coll=src)
        box(f"h_win{sx}", (1.5, 0.25, 1.3), (sx * 2.7, -3.55, 3.2), emitm("#ffb347", 2.4), 0.05, coll=src)
    sphere("h_skull", 0.5, (0, -3.8, 3.4), Mk, coll=src, seg=10)
    for sx in (-1, 1):
        sphere(f"h_eye{sx}", 0.12, (sx * 0.2, -4.2, 3.45), M("#1a1010"), coll=src, seg=6)
    return src


def anchor_src():
    src = D.collections.new("ANCHOR")
    Mi = M("#3a3f4a", 0.45, metal=0.7)
    cyl("a_shaft", 0.22, 3.8, (0, 0, 0.3), Mi, verts=10, rot=(0, 90, 0), coll=src)
    cyl("a_stock", 0.18, 2.0, (1.6, 0, 0.3), Mi, verts=10, rot=(90, 0, 0), coll=src)
    sphere("a_ring", 0.34, (1.95, 0, 0.3), Mi, (1, 1, 1), coll=src, seg=10)
    for sy in (-1, 1):
        box(f"a_fl{sy}", (0.45, 0.28, 1.5), (-1.7, sy * 0.7, 0.3), Mi, 0.05, rot=(0, 0, sy * 45), coll=src)
    return src


def boot_src():
    src = D.collections.new("BOOT")
    Mb = M("#5a3a22", 0.6)
    box("b_leg", (1.1, 1.1, 1.9), (0, 0, 1.0), Mb, 0.2, coll=src)
    box("b_foot", (1.1, 2.1, 0.9), (0, -0.5, 0.45), Mb, 0.2, coll=src)
    box("b_sole", (1.14, 2.14, 0.2), (0, -0.5, 0.1), M("#1c1410", 0.8), 0.05, coll=src)
    return src


def bone_prop(name, loc, ln=3.0, r=0.4, rot=(0, 0, 0), coll=None):
    Mk = M("#f4ecd8", 0.5)
    root = empty(name, loc, coll=coll, rot=rot)
    cyl(name + "_s", r, ln, (0, 0, 0), Mk, verts=10, parent=root, coll=coll)
    for s in (-1, 1):
        sphere(f"{name}_k{s}", r * 1.5, (0, 0, s * ln / 2), Mk, parent=root, coll=coll, seg=10)
    return root


def lamp(name, x, y, h=7.0):
    Mk = M("#e9ddc4", 0.55)
    cyl(name + "_p", 0.28, h, (x, y, h / 2), Mk, verts=10)
    sphere(name + "_b", 0.7, (x, y, h + 0.4), emitm("#ffb347", 5.0), seg=12)
    sphere(name + "_c", 0.4, (x, y, h - 0.4), Mk, seg=8)


def clock12(loc):
    root = empty("clock", loc)
    cyl("clk_post", 0.45, 9.0, (0, 0, -5.0), M("#e9ddc4", 0.55), verts=10, parent=root)
    cyl("clk_face", 2.2, 0.3, (0, 0, 0), M("#f6f0e0", 0.5), verts=32, rot=(90, 0, 0), parent=root)
    cyl("clk_rim", 2.4, 0.2, (0, 0.1, 0), M("#3a2a24", 0.4), verts=32, rot=(90, 0, 0), parent=root)
    box("clk_h1", (0.16, 0.08, 1.3), (0, -0.22, 0.65), M("#1a1a1a"), 0.02, parent=root)
    box("clk_h2", (0.12, 0.08, 1.8), (0, -0.24, 0.9), M("#1a1a1a"), 0.02, parent=root)
    for i in range(12):
        a = math.radians(i * 30)
        box(f"clk_t{i}", (0.1, 0.06, 0.3), (math.sin(a) * 1.85, -0.2, math.cos(a) * 1.85), M("#1a1a1a"), 0.0,
            parent=root, rot=(0, -i * 30, 0))
    return root


def rope_line(name, p, q, r=0.14, col="#c8a36a"):
    p, q = Vector(p), Vector(q)
    d = q - p
    ob = cyl(name, r, d.length, tuple((p + q) / 2), M(col, 0.8), verts=8)
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    return ob


# ================================================================== fx
def pop_text(name, body, loc, t, size=1.0, col="#ffe14a", yaw=0, dur=None, outline="#1a1a22"):
    root = empty(name, loc, rot=(0, 0, yaw))
    text(name + "_t", body, (0, 0, 0), size, emitm(col, 2.5), extrude=0.08 * size, parent=root)
    text(name + "_o", body, (0.04 * size, 0.06 * size, -0.04 * size), size, M(outline, 0.6), extrude=0.06 * size,
         parent=root)
    root.scale = (0.01,) * 3
    root.keyframe_insert("scale", frame=F(t - 0.04))
    root.scale = (1.25,) * 3
    root.keyframe_insert("scale", frame=F(t + 0.08))
    root.scale = (1.0,) * 3
    root.keyframe_insert("scale", frame=F(t + 0.16))
    if dur:
        root.keyframe_insert("scale", frame=F(t + dur - 0.1))
        root.scale = (0.01,) * 3
        root.keyframe_insert("scale", frame=F(t + dur))
    noise(root, "rotation_euler", 1, 0.04, 8)
    return root


def sparkle_on(name, loc, t, s=1.0, n=10, seed=0, col="#fff1a0"):
    rnd = random.Random(seed)
    Ms = mat("sp_" + col, hexc(col), 0.3, emit=hexc(col), estr=10)
    for i in range(n):
        p = Vector(loc) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.5, 1))) * s
        o = sphere(f"{name}{i}", 0.09 * s, tuple(p), Ms, seg=8)
        ts = t + rnd.uniform(0, 0.5)
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=F(ts - 0.05))
        o.scale = (1.6, 1.6, 1.6)
        o.keyframe_insert("scale", frame=F(ts + 0.08))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=F(ts + 0.3))


def steam(name, loc, t, n=6, seed=0, s=1.0):
    rnd = random.Random(seed)
    Ms = mat("steam", (0.9, 1.0, 0.85), 0.9, emit=(0.7, 0.9, 0.6), estr=0.5, alpha=0.4)
    for i in range(n):
        p = Vector(loc) + Vector((rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), 0)) * s
        o = sphere(f"{name}{i}", 0.5 * s, tuple(p), Ms, seg=10)
        ts = t + rnd.uniform(0, 0.35)
        o.scale = (0.1,) * 3
        o.keyframe_insert("scale", frame=F(ts))
        o.keyframe_insert("location", frame=F(ts))
        o.scale = (1.5,) * 3
        o.location = (p.x + rnd.uniform(-0.5, 0.5), p.y, p.z + 2.6 * s)
        o.keyframe_insert("scale", frame=F(ts + 0.5))
        o.keyframe_insert("location", frame=F(ts + 0.7))
        o.scale = (0.05,) * 3
        o.keyframe_insert("scale", frame=F(ts + 0.8))


def bubbles(prefix, area, z, t0, t1, n=16, seed=0):
    rnd = random.Random(seed)
    Mbub = mat("bubble", (0.8, 1.0, 0.6), 0.1, emit=(0.6, 1.0, 0.4), estr=1.6)
    for i in range(n):
        x, y = rnd.uniform(*area[0]), rnd.uniform(*area[1])
        r = rnd.uniform(0.12, 0.38)
        o = sphere(f"{prefix}{i}", r, (x, y, z), Mbub, seg=8)
        ts = t0 + rnd.uniform(0, max(0.1, t1 - t0 - 0.4))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=F(ts))
        o.keyframe_insert("location", frame=F(ts))
        o.scale = (1.0,) * 3
        o.keyframe_insert("scale", frame=F(ts + 0.12))
        o.location = (x, y, z + rnd.uniform(0.8, 1.8))
        o.keyframe_insert("location", frame=F(ts + 0.5))
        o.scale = (1.3,) * 3
        o.keyframe_insert("scale", frame=F(ts + 0.48))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=F(ts + 0.54))


def debris(prefix, center, spread, t0, dur=1.2, n=24, seed=0, fall=14.0, size=0.5):
    rnd = random.Random(seed)
    Mb = M("#efe3c8", 0.6)
    for i in range(n):
        p = (center[0] + rnd.uniform(-spread[0], spread[0]), center[1] + rnd.uniform(-spread[1], spread[1]),
             center[2] + rnd.uniform(0, spread[2]))
        sz = size * rnd.uniform(0.5, 1.6)
        ob = box(f"{prefix}{i}", (sz, sz * 0.7, sz * 1.8), p, Mb, 0.05,
                 rot=(rnd.uniform(0, 180), rnd.uniform(0, 180), rnd.uniform(0, 180)))
        ts = t0 + rnd.uniform(0, dur * 0.4)
        sets.set_obj_visible(ob, t0 - 0.05, False)
        sets.set_obj_visible(ob, ts, True)
        ob.keyframe_insert("location", frame=F(ts))
        ob.location = (p[0] + rnd.uniform(-1.5, 1.5), p[1] + rnd.uniform(-1.5, 1.5), p[2] - fall * rnd.uniform(0.6, 1.0))
        ob.keyframe_insert("location", frame=F(ts + dur))
        for ax in range(3):
            noise(ob, "rotation_euler", ax, 3.0, 5)


def pulse(ob, times, amp=0.03, dur=0.35, base=(1.0, 1.0, 1.0)):
    """Squeeze a big object (the stomach shell) at the given times."""
    ob.scale = base
    ob.keyframe_insert("scale", frame=1)
    for t in times:
        for dt, k in ((-0.02, 0.0), (dur * 0.35, 1.0), (dur, 0.0)):
            f = 1.0 - amp * k
            ob.scale = (base[0] * f, base[1] * f, base[2] * (1.0 - amp * 0.6 * k))
            ob.keyframe_insert("scale", frame=F(t + dt))


def hop(ob, t, h=1.0, dur=0.36):
    z0 = ob.location[2]
    ob.location[2] = z0
    ob.keyframe_insert("location", index=2, frame=F(t))
    ob.location[2] = z0 + h
    ob.keyframe_insert("location", index=2, frame=F(t + dur * 0.45))
    ob.location[2] = z0
    ob.keyframe_insert("location", index=2, frame=F(t + dur))


def shk(cam, a=1.0, rot=0.012, loc=0.18, sc=3.5):
    """Violent camera shake."""
    for i in range(3):
        noise(cam.ob, "rotation_euler", i, rot * a * (0.6 if i == 1 else 1.0), sc)
        noise(cam.ob, "location", i, loc * a, sc + 1)


# ================================================================== the set
class T:
    pass


def town(mood="night", tide=0.5, houses=True, ribs=True, cobble=True, beam=True, lamps=True, crack=1.0,
         tide_flow_t=None):
    """The stomach town. tide = z or (t0, z0, t1, z1)."""
    cfg = MOODS[mood]
    world(cfg["world"], 0.35)
    o = T()
    o.cfg = cfg
    o.shell = lathe("shell", PROFILE, 72,
                    flesh("wall", "#c4505f", "#7a1a2e", scale=0.5, rough=0.22, bump=0.9, emit=0.3, folds=True))
    try:
        o.shell.visible_shadow = False
    except Exception:
        pass
    plane("floor", 130, 130, (0, 0, 0), flesh("floor", "#a8665a", "#4a2228", scale=0.7, rough=0.35, bump=0.8, emit=0.08))
    # the crack of light high in the neck
    o.crack = plane("crack", 3.4, 0.9, (0, 0, CRACK_Z), emitm("#fff2c0", 60.0 * crack))
    if beam:
        bm = mat("beam", (1.0, 0.92, 0.65), 0.5, emit=(1.0, 0.9, 0.6), estr=0.45, alpha=0.05)
        cyl("beam", 16.0, CRACK_Z - 2, (0, 0, CRACK_Z / 2), bm, verts=40, r2=1.4)
    # lights
    light("sun", "SUN", (0, 0, 60), cfg["sun_s"], cfg["sun"], 2.0, rot=(38, 0, -20))
    light("fill", "AREA", (0, -42, 36), cfg["fill_e"], cfg["fill"], 34, target=(0, 0, 6))
    light("wallfill", "POINT", (0, 0, 46), cfg["fill_e"] * 0.45, cfg["fill"], 6.0)
    light("tideglow", "POINT", (0, -6, 2.6), cfg["glow"], (0.45, 1.0, 0.25), 1.5)
    light("beam_l", "SPOT", (0, 0, CRACK_Z - 2), cfg["beam_e"] * crack, cfg["beam"], 1.0, rot=(0, 0, 0), spot=26, blend=0.6)
    # tide
    mt = tide_mat()
    if isinstance(tide, tuple):
        t0, z0, t1, z1 = tide
        o.tide = plane("tide", 130, 130, (0, 0, z0), mt)
        o.tide.keyframe_insert("location", index=2, frame=F(t0))
        o.tide.location[2] = z1
        o.tide.keyframe_insert("location", index=2, frame=F(t1))
    else:
        o.tide = plane("tide", 130, 130, (0, 0, tide), mt)
    if tide_flow_t:
        tide_flow(mt, *tide_flow_t)
    o.houses = []
    if houses:
        hs = house_src()
        spots = [(25, 33), (50, 31), (75, 33), (105, 34), (130, 31), (155, 33), (0, 40), (180, 40), (200, 38), (340, 38)]
        for k, (ang, r) in enumerate(spots):
            x, y = r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang))
            sc = 1.0 + 0.12 * ((k * 5) % 3)
            o.houses.append(instance(f"house{k}", hs, (x, y, 0), (sc,) * 3, None,
                                     (0, 0, facing((x, y), (0, 0)) + (k % 3 - 1) * 8)))
    if ribs:
        rs = rib_src()
        for k in range(20):
            instance(f"ribi{k}", rs, (0, 0, 0), (1, 1, 1), None, (0, 0, 9 + 18 * k))
    if cobble:
        rnd = random.Random(11)
        an, bt = anchor_src(), boot_src()
        for k in range(150):
            r, a = 8 + 44 * math.sqrt(rnd.random()), rnd.uniform(0, math.tau)
            x, y = r * math.cos(a), r * math.sin(a)
            if rnd.random() < 0.5:
                instance(f"cb{k}", an, (x, y, 0.25), (1.0 + rnd.random() * 0.5,) * 3, None, (0, 0, rnd.uniform(0, 360)))
            else:
                instance(f"cb{k}", bt, (x, y, 0.0), (1.1,) * 3, None, (rnd.choice((0, 0, 80)), 0, rnd.uniform(0, 360)))
    if lamps:
        for k, (x, y) in enumerate([(-14, -4), (14, -4), (-26, 8), (26, 8)]):
            lamp(f"lamp{k}", x, y)
    return o


# ================================================================== cast
def eli(t0, t1, expr="neutral", loc=(-3.5, -7.0, 0.0), rot=0.0):
    ch = chars.Char("Eli", skin="#f1dfc6", shirt="#d8483f", pants="#2f3f6a", hair="spiky", hair_color="#5a3a22",
                    face="kid", vneck="#f08a7e", loc=loc, rot=rot)
    return story._live(ch, t0, t1, expr)


def leah(t0, t1, expr="neutral", loc=(3.5, -6.0, 0.0), rot=0.0):
    ch = chars.Char("Leah", skin="#f1dfc6", shirt="#4fa860", pants="#3a3a4a", hair="bun", hair_color="#c87a3a",
                    face="girl", sleeves="long", loc=loc, rot=rot, scale=1.08)
    return story._live(ch, t0, t1, expr)


def folk_src(name, t0, t1, ids, mode="worry", seed=0, spread=3.0):
    src = D.collections.new(name)
    rnd = random.Random(seed)
    for i in ids:
        k = chars.kid(i, coll=src)
        k.pose(t0, loc=(rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), 0), rot=rnd.uniform(-25, 25))
        k.blink(t0, t1)
        if mode == "worry":
            k.face(t0, "worried")
            k.pose(t0, armL=(140, -25), armR=(140, -25), head=(0, 6, 0))
            k.breathe(1.0)
        elif mode == "shake":
            k.face(t0, "worried")
            k.pose(t0, armL=(100, -30), armR=(100, -30))
            story.acting.shake(k, t0 + rnd.uniform(0, 0.3), n=5, amp=20, rate=6.0)
        elif mode == "cling":
            k.face(t0, "scared")
            k.pose(t0, armL=(176, 6), armR=(176, 6), legL=(10, 3), legR=(-8, -3))
            k.talk(t0, t1, open_m="grimace", wide_m="scream", rest="frown", syll=0.2)
            dangle(k, t0, t1)
        elif mode == "cheer":
            k.face(t0, "joy")
            k.act(t0, "cheer")
            k.jump(t0 + rnd.uniform(0, 0.3), 1.3, 0.45)
            k.talk(t0, t1, open_m="open_smile", wide_m="laugh", rest="open_smile", syll=0.12)
        elif mode == "stare":
            k.face(t0, "lookup")
            k.pose(t0, head=(0, -30, 0), armL=(10, 8), armR=(10, 8))
        elif mode == "sit":
            k.face(t0, "sleepy")
            k.pose(t0, legL=(85, 3), legR=(85, -3), armL=(30, 6), armR=(30, 6), head=(0, 14, 0))
    return src


def folk(src, n, xr, yr, face=(0, -30), seed=0, z=0.0, scale=1.0, jit=35, pts=None):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        if pts:
            x, y, zz = pts[i % len(pts)]
        else:
            x, y, zz = rnd.uniform(*xr), rnd.uniform(*yr), z
        yaw = facing((x, y), face) + rnd.uniform(-jit, jit)
        ob = instance(f"{src.name}_f{i}", src, (x, y, zz), (scale,) * 3, None, (0, 0, yaw))
        noise(ob, "location", 2, 0.1, 9)
        out.append(ob)
    return out


def climb(ch, t0, t1, z0, z1, x=0.0, step=0.26, theta_y=1.25):
    n = max(1, int((t1 - t0) / step))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        z = z0 + (z1 - z0) * i / n
        s = 1 if i % 2 == 0 else -1
        ch.pose(t, interp="LINEAR", loc=(x, wall_r(z) - theta_y, z), rot=180)
        ch.pose(t, armL=(150 + 22 * s, 8), armR=(150 - 22 * s, 8), legL=(60 - 25 * s, 4), legR=(60 + 25 * s, 4),
                torso=(0, -5, 0))
    return ch


def tremble(ch, amp=1.0):
    noise(ch.hip, "rotation_euler", 1, 0.07 * amp, 2.2)
    noise(ch.hip, "rotation_euler", 0, 0.05 * amp, 2.6)
    noise(ch.neck, "rotation_euler", 2, 0.09 * amp, 2.0)
    noise(ch.hip, "location", 0, 0.08 * amp, 2.3)


def wide(cam, t0, t1, p0, p1, a0, a1, lens=22, fstop=8.0, **kw):
    cam.key(t0, p0, a0, lens=lens, focus=a0, fstop=fstop)
    cam.key(t1, p1, a1, lens=kw.get("lens1", lens), focus=a1, fstop=fstop, ease="EASE_IN_OUT")
    return cam


# ================================================================== shots
# ---- 1  HOOK: from Eli's gasping face, crane up to reveal the whole stomach town
@S(1, 0, 3, "HOOK: Eli's face -> crane up, the stomach town and the beam of light")
def s01(t0, t1):
    town("night", tide=0.55)
    e = eli(t0, t1, "gasp", loc=(0, -6, 0), rot=0)
    e.act(t0, "recoil", expr="gasp")
    look_at(e, t0 + 0.05, (0, -30, 22))
    cam = Cam()
    fp = (0, -6, 4.7)
    cam.key(t0, (0.4, -8.2, 4.6), fp, lens=34, focus=fp, fstop=2.2)
    cam.key(t0 + 0.35, (0.5, -12, 6.5), fp, lens=30, focus=fp, fstop=3.5)
    cam.key(t1, (0, -42, 30), (0, 6, 40), lens=20, focus=(0, 6, 40), fstop=10.0, ease="EASE_IN_OUT")
    cam.crash(t0 + 0.4, 30, 22, 0.35)
    cam.handheld(0.6)
    sfx(t0 + 0.02, "whoosh", 0.9)
    sfx(t0 + 0.0, "rumble", 0.8)
    sfx(t0 + 0.55, "boom", 0.4)


# ---- 2  "inside a stomach," tilt up the dome, walls squeeze
@S(2, 3, 6, "inside a stomach: low angle up the dome, the walls squeeze")
def s02(t0, t1):
    o = town("night", tide=0.5)
    pulse(o.shell, [t0 + 0.35, t0 + 1.0], 0.035)
    cam = Cam()
    cam.key(t0, (0, -30, 2.0), (0, 0, 50), lens=22, focus=(0, 0, 50), fstop=10)
    cam.key(t1, (0, -26, 4.5), (0, 8, 128), lens=17, focus=(0, 8, 128), fstop=10, ease="EASE_IN_OUT")
    cam.handheld(0.7)
    sfx(t0 + 0.3, "growl", 0.9)
    sfx(t0 + 0.95, "creak", 0.6)


# ---- 3  "and every night": street, lamps, townsfolk walking home
@S(3, 6, 9, "and every night: tracking along the lamp-lit street")
def s03(t0, t1):
    town("night", tide=0.4)
    for i, (x0, y0, d) in enumerate([(-18, -8, 1), (-12, -6, 1), (4, -9, -1), (12, -7, -1)]):
        k = townie(i + 2, t0, t1, "sleepy")
        k.walk(t0, t1, (x0, y0, 0), (x0 + 7 * d, y0, 0), rate=2.0)
    cam = Cam()
    cam.key(t0, (-20, -17, 3.2), (-10, 0, 3.0), lens=24, focus=14, fstop=7)
    cam.key(t1, (10, -17, 3.6), (20, 0, 3.2), lens=24, focus=14, fstop=7, ease="EASE_IN_OUT")
    cam.handheld(1.0)
    sfx(t0 + 0.05, "footsteps", 0.6)
    sfx(t0 + 0.1, "crickets", 0.5)


# ---- 4  "the floor": macro, the floor wet and shining
@S(4, 9, 11, "the floor: low macro, wet cobbles of boots")
def s04(t0, t1):
    town("night", tide=(t0, 0.02, t1 + 1.2, 0.5), tide_flow_t=(t0, t1 + 1.3))
    bubbles("fb", ((-6, 6), (-6, 2)), 0.1, t0, t1, 6, seed=3)
    cam = Cam()
    cam.key(t0, (-2.5, -14, 0.5), (-1, -6, 0.3), lens=36, focus=(-1, -6, 0.3), fstop=2.4)
    cam.key(t1, (0.5, -9.5, 0.7), (1, -3, 0.4), lens=36, focus=(1, -3, 0.4), fstop=2.4, ease="EASE_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.1, "drip", 0.7)
    sfx(t0 + 0.4, "drip", 0.5)


# ---- 5  "gets wetter.": Eli's boots, tide creeping up, tilt to his worried face
@S(5, 11, 13, "gets wetter: Eli's boots, water rising, tilt up to worry")
def s05(t0, t1):
    town("night", tide=(t0, 0.3, t1, 1.1), tide_flow_t=(t0, t1))
    e = eli(t0, t1, "worried", loc=(0, -6, 0))
    e.act(t0, "recoil", strength=0.5, expr="worried")
    e.pose(t0 + 0.3, head=(0, 22, 0))
    e.pose(t1, head=(0, 6, 0))
    cam = Cam()
    cam.key(t0, (1.8, -9.5, 0.6), (0, -6, 0.5), lens=30, focus=(0, -6, 0.5), fstop=2.4)
    cam.key(t1, (2.6, -10.5, 3.0), (0, -6, 4.0), lens=30, focus=(0, -6, 4.0), fstop=2.4, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.05, "splash", 0.6)
    sfx(t0 + 0.7, "gulp", 0.5)


# ---- 6  "We call it": Eli points at the floor
@S(6, 13, 16, "We call it: Eli points down at the water")
def s06(t0, t1):
    town("night", tide=0.9, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "smile", loc=(0, -6, 0))
    e.act(t0, "point", expr="talk")
    e.pose(t0, armR=(60, -6))
    e.pose(t0 + 0.2, armR=(80, 8), head=(0, 12, 0))
    lips(e, t0, t1)
    cam = Cam()
    cam.push(t0, t1, up((0, -6, 0), 3.8), 11.0, 7.0, yaw=-22, pitch=6, lens=30, yaw1=-8, fstop=3.2)
    cam.handheld(0.6)
    sfx(t0 + 0.1, "whoosh", 0.4)


# ---- 7  "the tide.": a green wave rolls at the camera
@S(7, 16, 18, "the tide: green wave rolls at the camera, crash zoom")
def s07(t0, t1):
    o = town("night", tide=(t0, 0.5, t1, 1.8), tide_flow_t=(t0, t1))
    Mw = mat("tide", hexc("#2f8f2a"), 0.12, emit=hexc("#3fae20"), estr=0.28, alpha=0.62)
    wv = box("wave", (70, 6, 5.5), (0, 30, 2.6), Mw, 0.8)
    wv.keyframe_insert("location", frame=F(t0))
    wv.location = (0, -14, 2.6)
    wv.keyframe_insert("location", frame=F(t1))
    wv.rotation_euler = (math.radians(-12), 0, 0)
    for i in range(14):
        sp = sphere(f"spr{i}", 0.5, (random.uniform(-14, 14), -14, 3), mat("spr", (0.9, 1, 0.8), 0.2, emit=(0.5, 1, 0.4), estr=1.5),
                    seg=8)
        sp.scale = (0.01,) * 3
        sp.keyframe_insert("scale", frame=F(t0 + 0.7))
        sp.scale = (1.4,) * 3
        sp.keyframe_insert("scale", frame=F(t0 + 0.9))
        sp.keyframe_insert("location", frame=F(t0 + 0.8))
        sp.location[2] = 9
        sp.keyframe_insert("location", frame=F(t1))
    e = eli(t0, t1, "gasp", loc=(-5, -10, 0), rot=15)
    e.act(t0 + 0.5, "brace", expr="scream")
    pop_text("tide_txt", "THE TIDE", (0, -4, 11), w(17), 3.6, "#9bff4a", dur=t1 - w(17) - 0.05)
    cam = Cam()
    cam.key(t0, (0, -26, 3.0), (0, 8, 3), lens=28, focus=(0, 8, 3), fstop=8)
    cam.key(t1, (0, -27, 5.0), (0, 4, 5), lens=28, focus=(0, 4, 5), fstop=8, ease="EASE_IN")
    cam.crash(w(17), 28, 18, 0.14)
    shk(cam, 0.6)
    sfx(w(17) - 0.15, "whoosh", 1.0)
    sfx(w(17) + 0.25, "splash", 1.0)


# ---- 8  "By midnight": the bone clock strikes 12, tide rising below
@S(8, 18, 21, "By midnight: whip to the clock at 12")
def s08(t0, t1):
    town("night", tide=(t0, 1.2, t1, 2.0), tide_flow_t=(t0, t1))
    ck = clock12((0, 6, 11))
    ck.scale = (1.7, 1.7, 1.7)
    cam = Cam()
    cam.whip(t0, t0 + 0.2, (14, -22, 3), (0, 6, 9), (4, -17, 12), (0, 6, 11), lens=26)
    cam.key(t1, (0.5, -13.5, 11.5), (0, 6, 11), lens=26, focus=(0, 6, 11), fstop=3.0, ease="EASE_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.2, "ding", 0.9)
    sfx(t0 + 0.6, "ding", 0.9)


# ---- 9  "reaches your knees": water at the knee
@S(9, 21, 24, "reaches your knees: waterline at Eli's knees, tilt to face")
def s09(t0, t1):
    town("night", tide=(t0, 1.2, t1, 2.3), tide_flow_t=(t0, t1))
    e = eli(t0, t1, "worried", loc=(0, -6, 0))
    e.act(t0, "recoil", strength=0.6, expr="worried")
    cam = Cam()
    cam.key(t0, (4.0, -14, 2.2), (0, -6, 2.6), lens=28, focus=(0, -6, 2.6), fstop=3.0)
    cam.key(t1, (-3.0, -13, 4.0), (0, -6, 4.2), lens=30, focus=(0, -6, 4.2), fstop=3.0, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0 + 0.1, "splash", 0.6)
    sfx(t0 + 0.55, "gasp", 0.5)


# ---- 10  "and it": Eli feels the sting
@S(10, 24, 26, "and it: Eli winces, bubbles at his legs")
def s10(t0, t1):
    town("night", tide=2.3, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "worried", loc=(0, -6, 0))
    e.face(t0 + 0.3, "scared")
    e.act(t0 + 0.3, "hands_face", strength=0.6)
    bubbles("bb", ((-2, 2), (-8, -4)), 2.3, t0, t1, 12, seed=1)
    cam = Cam()
    cam.push(t0, t1, (0, -6, 3.6), 10.5, 6.0, yaw=15, pitch=6, lens=30, fstop=3.0)
    cam.handheld(0.8)
    sfx(t0 + 0.1, "bubble", 0.8)
    sfx(t0 + 0.3, "sizzle", 0.8)


# ---- 11  "burns,": Eli jumps and screams
@S(11, 26, 27, "burns: Eli jumps, screams, steam, shake")
def s11(t0, t1):
    town("night", tide=2.3, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "scream", loc=(0, -6, 0))
    e.jump(t0 + 0.05, 2.0, 0.55)
    e.act(t0 + 0.05, "panic" if False else "hands_head", expr="scream")
    steam("st", (0, -6, 2.3), t0, 7, seed=2, s=1.4)
    cam = Cam()
    cam.key(t0, (0, -14.5, 4.4), (0, -6, 4.4), lens=34, focus=(0, -6, 4.4), fstop=3.0)
    cam.key(t1, (0, -11.5, 5.0), (0, -6, 5.0), lens=36, focus=(0, -6, 5.0), fstop=3.0, ease="EASE_OUT")
    cam.crash(t0, 36, 26, 0.12)
    shk(cam, 1.0)
    sfx(t0 + 0.02, "sizzle", 1.0)
    sfx(t0 + 0.05, "scream_kid", 0.9)
    sfx(t0 + 0.1, "splash", 0.8)


# ---- 12  "so we climb": everyone runs for the ribs
@S(12, 27, 30, "so we climb: townsfolk run toward the camera for the ribs")
def s12(t0, t1):
    town("night", tide=2.0, tide_flow_t=(t0, t1))
    ch = [eli(t0, t1, "scared", loc=(-3, 6, 0))]
    ch[0].run(t0, t1, (-3, 6, 0), (-6, -22, 0))
    for i, (x, y) in enumerate([(4, 10), (-10, 12), (9, 4), (0, 14)]):
        k = townie(i + 3, t0, t1, "scream")
        k.run(t0, t1, (x, y, 0), (x * 1.3, y - 32, 0))
    cam = Cam()
    cam.key(t0, (0, -14, 3.0), (0, 6, 3.4), lens=26, focus=(0, 6, 3.4), fstop=6)
    cam.key(t1, (0, -34, 4.2), (0, -6, 3.4), lens=26, focus=(0, -6, 3.4), fstop=6, ease="EASE_IN_OUT")
    shk(cam, 0.5)
    sfx(t0 + 0.0, "footsteps", 1.0)
    sfx(t0 + 0.05, "crowd", 0.5)
    sfx(t0 + 0.4, "splash", 0.5)


# ---- 13  "the ribs": a giant rib seen from its foot, climbing folk
@S(13, 30, 33, "the ribs: crane up a giant rib full of climbers")
def s13(t0, t1):
    town("night", tide=2.0, tide_flow_t=(t0, t1))
    src = folk_src("CL13", t0, t1, [1, 4, 6, 9], "cling", seed=3, spread=0.8)
    pts = [wall_pt(261, z, 3.2) for z in (6, 16, 27, 38, 50)]
    folk(src, 5, None, None, face=(0, 0), pts=pts, jit=6, scale=0.85)
    cam = Cam()
    cam.key(t0, (-6, -38, 2.0), wall_pt(261, 14, 1), lens=22, focus=wall_pt(261, 14, 1), fstop=8)
    cam.key(t1, (-4, -44, 38), wall_pt(261, 70, 1), lens=20, focus=wall_pt(261, 70, 1), fstop=8, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0 + 0.05, "rise", 0.6)
    sfx(t0 + 0.2, "crowd", 0.5)


# ---- 14  "wait for morning.": Eli sits on a rib, yawns; green tide glows far below
@S(14, 33, 36, "wait for morning: Eli sits on a rib, orbit, tide glows below")
def s14(t0, t1):
    town("dusk", tide=3.0, tide_flow_t=(t0, t1))
    th = 252
    p = wall_pt(th, 24, 3.0)
    e = eli(t0, t1, "sleepy", loc=(p[0], p[1], p[2] - 1.9), rot=facing(p, (0, 0)))
    e.pose(t0, legL=(85, 3), legR=(85, -3), armL=(30, 6), armR=(30, 6), head=(0, 12, 0))
    e.face(t0 + 0.8, "yawn")
    e.pose(t0 + 0.8, head=(0, -10, 0), armL=(120, 20), armR=(120, 20))
    e.face(t0 + 1.25, "relief")
    tgt = (p[0], p[1], p[2] + 1.0)
    cam = Cam()
    cam.orbit(t0, t1, tgt, 8.5, 150, 215, pitch=-8, lens=28, fstop=4.0)
    cam.handheld(0.5)
    sfx(t0 + 0.7, "yawn", 0.6)
    sfx(t0 + 0.0, "wind", 0.4)


# ---- 15  "Houses are built": houses pop up one by one
@S(15, 36, 39, "Houses are built: houses pop up, whip across the row")
def s15(t0, t1):
    o = town("dusk", tide=0.6, tide_flow_t=(t0, t1))
    for k, h in enumerate(o.houses):
        sc = h.scale[0]
        tp = t0 + 0.05 + 0.1 * k
        h.scale = (0.01,) * 3
        h.keyframe_insert("scale", frame=F(tp))
        h.scale = (sc * 1.18,) * 3
        h.keyframe_insert("scale", frame=F(tp + 0.14))
        h.scale = (sc,) * 3
        h.keyframe_insert("scale", frame=F(tp + 0.24))
        sfx(tp + 0.05, "place", 0.5)
    cam = Cam()
    cam.key(t0, (-26, -14, 6), (-10, 28, 5), lens=22, focus=(-10, 28, 5), fstop=8)
    cam.key(t1, (26, -14, 8), (8, 28, 5), lens=22, focus=(8, 28, 5), fstop=8, ease="EASE_IN_OUT")
    cam.handheld(0.8)
    sfx(t0 - 0.02, "whoosh", 0.7)
    sfx(t0 + 0.35, "pop", 0.5)


# ---- 16  "from bones.": push along a bone wall, skull knocker
@S(16, 39, 41, "from bones: slide along the bone wall, skull knocker")
def s16(t0, t1):
    town("dusk", tide=0.5)
    hs = house_src()
    instance("hero_house", hs, (3, -2, 0), (1.35,) * 3, None, (0, 0, 0))
    cam = Cam()
    cam.key(t0, (-9, -24.0, 3.6), (-1, -4.0, 3.0), lens=30, focus=(-1, -4.5, 3.0), fstop=4.0)
    cam.key(t1, (2.0, -21.0, 4.8), (3, -4.8, 4.2), lens=32, focus=(3, -5.4, 4.2), fstop=4.0, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.1, "creak", 0.5)
    sfx(t0 + 0.55, "clink", 0.5)


# ---- 17  "Streets are paved": tracking low over the cobbles
@S(17, 41, 45, "Streets are paved: low tracking over cobbles")
def s17(t0, t1):
    town("dusk", tide=0.12, tide_flow_t=(t0, t1))
    cam = Cam()
    cam.key(t0, (-12, -9, 0.9), (-4, -3, 0.5), lens=28, focus=(-4, -3, 0.5), fstop=2.8)
    cam.key(t1, (12, -9, 1.1), (4, -3, 0.5), lens=28, focus=(4, -3, 0.5), fstop=2.8, ease="EASE_IN_OUT")
    cam.handheld(0.7)
    sfx(t0 + 0.05, "footsteps", 0.5)
    sfx(t0 + 0.6, "clink", 0.5)


# ---- 18  "with swallowed anchors": hero anchor
@S(18, 45, 47, "with swallowed anchors: hero anchor, orbit")
def s18(t0, t1):
    town("dusk", tide=0.12, cobble=False)
    an = anchor_src()
    a = instance("hero_anchor", an, (0, -4, 1.5), (2.0,) * 3, None, (0, 0, 20))
    a.rotation_euler = (math.radians(0), math.radians(-70), math.radians(20))
    sparkle_on("anc", (0.2, -4.4, 3.2), t0 + 0.2, 1.2, 8, seed=4)
    cam = Cam()
    cam.orbit(t0, t1, (0, -4, 2.8), 13.0, -35, 40, pitch=10, lens=30, fstop=4.0)
    cam.handheld(0.5)
    sfx(t0 + 0.1, "clink", 0.9)
    sfx(t0 + 0.5, "ding", 0.4)


# ---- 19  "and boots.": hero boot, crash zoom, water pours out
@S(19, 47, 49, "and boots: giant boot, crash zoom, water pours out")
def s19(t0, t1):
    town("dusk", tide=0.12, cobble=False)
    bt = boot_src()
    b = instance("hero_boot", bt, (0, -4, 0), (2.6,) * 3, None, (0, 0, 25))
    Mw = mat("tide", hexc("#2f8f2a"), 0.12, emit=hexc("#3fae20"), estr=0.28, alpha=0.62)
    for i in range(6):
        d = sphere(f"pour{i}", 0.3, (0.0, -4.5, 5.0), Mw, seg=8)
        d.keyframe_insert("location", frame=F(t0 + 0.2 + i * 0.07))
        d.location = (0.3 * (i % 3 - 1), -5.2, 0.2)
        d.keyframe_insert("location", frame=F(t0 + 0.55 + i * 0.07))
    cam = Cam()
    cam.key(t0, (6, -20, 4.0), (0, -4, 2.8), lens=26, focus=(0, -4, 2.8), fstop=4.0)
    cam.key(t1, (2, -15, 4.2), (0, -4, 3.2), lens=30, focus=(0, -4, 3.2), fstop=4.0, ease="EASE_OUT")
    cam.crash(t0 + 0.05, 26, 40, 0.2)
    cam.handheld(0.6)
    sfx(t0 + 0.05, "whoosh", 0.7)
    sfx(t0 + 0.4, "splash", 0.8)
    sfx(t0 + 0.9, "drip", 0.6)


# ---- 20  "I'm Eli,": hero low angle
@S(20, 49, 51, "I'm Eli: low hero angle, wave, beam rim light")
def s20(t0, t1):
    town("dawn", tide=0.15, cobble=True, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "smile", loc=(0, -6, 0))
    e.act(t0, "wave", expr="talk")
    lips(e, t0, t1)
    tgt = (0, -6, 4.0)
    cam = Cam()
    cam.orbit(t0, t1, tgt, 8.2, -28, 22, pitch=-14, lens=26, fstop=3.0)
    cam.handheld(0.4)
    light("rim20", "POINT", (3, -2, 9), 900, (1.0, 0.85, 0.6), 0.5, target=tgt)
    sfx(t0 + 0.05, "whoosh", 0.5)
    sfx(t0 + 0.2, "sparkle", 0.5)


# ---- 21  "I'm twelve,": pop "12"
@S(21, 51, 53, "I'm twelve: arms up, 12 pops, crash zoom")
def s21(t0, t1):
    town("dawn", tide=0.15, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "happy", loc=(0, -6, 0))
    e.act(t0, "cheer", expr="grin")
    lips(e, t0, t1)
    pop_text("t12", "12", (2.2, -7.5, 8.2), w(52), 3.4, "#ffe14a", dur=t1 - w(52) - 0.05)
    sparkle_on("sp12", (2.2, -7.6, 8.4), w(52), 1.3, 10, seed=7)
    cam = Cam()
    cam.push(t0, t1, (0, -6, 5.0), 9.5, 6.3, yaw=10, pitch=-4, lens=28, yaw1=-12, fstop=3.2)
    cam.crash(w(52), 28, 20, 0.14)
    cam.handheld(0.6)
    sfx(w(52), "pop", 0.8)
    sfx(w(52), "ding", 0.6)


# ---- 22  "and my sister Leah": wide two-shot, Leah turns and waves
@S(22, 53, 58, "and my sister Leah: over Eli's shoulder, Leah turns and waves")
def s22(t0, t1):
    town("dawn", tide=0.15, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "smile", loc=(-3.2, -9.0, 0), rot=-25)
    e.act(t0, "point_l", expr="talk")
    lips(e, t0, t1)
    l = leah(t0, t1, "neutral", loc=(4.0, 3.0, 0), rot=180)
    l.pose(t0, armL=(5, 6), armR=(5, 6))
    l.pose(w(56) - 0.1, rot=180)
    l.pose(w(56) + 0.25, rot=-15)
    l.act(w(56) + 0.25, "wave", expr="happy")
    sparkle_on("lsp", (4, 2, 6.2), w(56) + 0.2, 1.0, 8, seed=9)
    cam = Cam()
    cam.key(t0, (-6.5, -15, 4.8), (3.5, 3, 3.6), lens=30, focus=(4, 3, 3.6), fstop=3.4)
    cam.key(t1, (-4.0, -9.5, 4.4), (3.8, 3, 4.0), lens=34, focus=(4, 3, 4.0), fstop=3.0, ease="EASE_IN_OUT")
    cam.handheld(0.7)
    sfx(w(56), "ding", 0.5)
    sfx(w(55), "whoosh", 0.4)


# ---- 23  "is obsessed": Leah's starry eyes, crash zoom
@S(23, 58, 60, "is obsessed: Leah's face, wide eyes looking up, crash zoom")
def s23(t0, t1):
    town("dawn", tide=0.15)
    l = leah(t0, t1, "lookup", loc=(0, -6, 0), rot=0)
    l.pose(t0, head=(0, -26, 0), armL=(120, -24), armR=(120, -24))
    l.face(t0 + 0.35, eyes="wide", mouth="grin")
    sparkle_on("os", (0, -7.2, 5.6), t0 + 0.1, 1.1, 12, seed=2)
    fp = (0, -6, 5.2)
    cam = Cam()
    cam.key(t0, (1.2, -11, 5.0), fp, lens=34, focus=fp, fstop=2.2)
    cam.key(t1, (0.4, -8.4, 5.4), fp, lens=40, focus=fp, fstop=2.0, ease="EASE_IN")
    cam.crash(t0 + 0.1, 34, 52, 0.4)
    cam.handheld(0.6)
    sfx(t0 + 0.15, "sparkle", 0.8)
    sfx(t0 + 0.0, "rise", 0.4)


# ---- 24  "with the throat.": tilt up, the whole dome converges to the neck
@S(24, 60, 62, "with the throat: fast tilt up to the neck")
def s24(t0, t1):
    town("dawn", tide=0.15)
    l = leah(t0, t1, "lookup", loc=(0, -6, 0), rot=0)
    l.pose(t0, head=(0, -26, 0), armL=(120, -24), armR=(120, -24))
    cam = Cam()
    cam.key(t0, (0, -9, 3.5), (0, -6, 4.8), lens=26, focus=(0, -6, 4.8), fstop=3.0)
    cam.key(t1, (0, -16, 6.0), (0, 2, 205), lens=17, focus=(0, 2, 205), fstop=12.0, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "rise", 0.8)
    sfx(t0 + 0.4, "whoosh", 0.7)


# ---- 25  "There's a crack of": fly up the dome to the crack
@S(25, 62, 66, "There's a crack: camera flies up the dome to the glowing slit")
def s25(t0, t1):
    town("dawn", tide=0.15, houses=False, cobble=False)
    cam = Cam()
    cam.key(t0, (0, -26, 40), (0, 0, 170), lens=20, focus=(0, 0, 170), fstop=12)
    cam.key(t1, (0, -10, 128), (0, 0, CRACK_Z), lens=22, focus=(0, 0, CRACK_Z), fstop=12, ease="EASE_IN_OUT")
    cam.crash(w(64) - 0.05, 22, 15, 0.25)
    cam.handheld(0.7)
    sfx(t0 + 0.0, "rise", 0.7)
    sfx(w(64), "sparkle", 0.9)
    sfx(w(64) - 0.1, "whoosh", 0.8)


# ---- 26  "of light up there.": close on the crack, rays
@S(26, 66, 69, "of light up there: slow push on the glowing crack")
def s26(t0, t1):
    town("dawn", tide=0.15, houses=False, cobble=False, ribs=True, crack=1.3)
    cam = Cam()
    cam.key(t0, (0, -8, 150), (0, 0, CRACK_Z), lens=26, focus=(0, 0, CRACK_Z), fstop=12)
    cam.key(t1, (0, -3, 188), (0, 0, CRACK_Z), lens=30, focus=(0, 0, CRACK_Z), fstop=12, ease="EASE_IN_OUT")
    cam.handheld(0.4)
    sfx(t0 + 0.1, "choir" if False else "sparkle", 0.6)
    sfx(t0, "wind", 0.5)


# ---- 27  "That's the way out,": Leah, determined, lit from above
@S(27, 69, 73, "That's the way out: Leah points up, light on her face")
def s27(t0, t1):
    town("dawn", tide=0.15, tide_flow_t=(t0, t1))
    l = leah(t0, t1, "determined", loc=(0, -6, 0), rot=0)
    l.act(t0 + 0.1, "point", expr="determined")
    l.pose(t0 + 0.3, armR=(168, -6), head=(0, -22, 0))
    l.face(t0 + 0.8, "grin")
    lips(l, t0, t1)
    tgt = (0, -6, 4.8)
    light("leahkey", "POINT", (0, -10, 12), 1500, (1.0, 0.88, 0.62), 0.6, target=tgt)
    cam = Cam()
    cam.orbit(t0, t1, tgt, 8.5, 30, -22, pitch=-12, lens=28, fstop=3.0)
    cam.handheld(0.4)
    sfx(t0 + 0.3, "whoosh", 0.5)
    sfx(t0 + 0.9, "sparkle", 0.5)


# ---- 28  "she says.": Eli's side-eye
@S(28, 73, 75, "she says: Eli's skeptical side-eye, slow push")
def s28(t0, t1):
    town("night", tide=0.6, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "sus", loc=(0, -6, 0), rot=20)
    e.act(t0 + 0.1, "shrug", expr="sus")
    cam = Cam()
    cam.push(t0, t1, (0, -6, 4.7), 7.0, 4.6, yaw=-24, pitch=2, lens=36, yaw1=-10, fstop=2.2)
    cam.handheld(0.5)
    sfx(t0 + 0.2, "bonk" if False else "click", 0.4)


# ---- 29  "Nobody has ever": crowd shakes heads
@S(29, 75, 78, "Nobody has ever: crowd shaking their heads, dolly right")
def s29(t0, t1):
    town("night", tide=0.7, tide_flow_t=(t0, t1))
    src = folk_src("SK29", t0, t1, [0, 2, 5, 7], "shake", seed=5, spread=2.0)
    folk(src, 6, (-22, 22), (-4, 14), face=(0, -30), seed=8, jit=20)
    cam = Cam()
    cam.key(t0, (-18, -16, 3.4), (-8, 2, 3.8), lens=26, focus=(-8, 2, 3.8), fstop=4.0)
    cam.key(t1, (18, -16, 3.6), (8, 2, 3.8), lens=26, focus=(8, 2, 3.8), fstop=4.0, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0 + 0.1, "crowd", 0.4)
    sfx(t0 + 0.4, "wind", 0.4)


# ---- 30  "climbed it.": looking up the wall, a boot falls and splashes
@S(30, 78, 80, "climbed it: looking up the wall, a boot falls and splashes")
def s30(t0, t1):
    town("night", tide=1.0, tide_flow_t=(t0, t1))
    bt = boot_src()
    fb = instance("fall_boot", bt, (-3, 48, 70), (1.6,) * 3, None, (0, 0, 20))
    fb.keyframe_insert("location", frame=F(t0))
    fb.keyframe_insert("rotation_euler", frame=F(t0))
    fb.location = (-3, 48, 1.0)
    fb.rotation_euler = (math.radians(540), math.radians(180), math.radians(30))
    fb.keyframe_insert("location", frame=F(t0 + 0.8))
    fb.keyframe_insert("rotation_euler", frame=F(t0 + 0.8))
    rope_line("old_rope", (4, 55.2, 76), (4.2, 56.4, 40), 0.18, "#8a7a5a")
    cam = Cam()
    cam.key(t0, (0, 36, 2.0), (0, 56, 62), lens=20, focus=(0, 56, 40), fstop=8)
    cam.key(t1, (0, 38, 3.2), (0, 56, 34), lens=22, focus=(0, 56, 20), fstop=8, ease="EASE_IN_OUT")
    shk(cam, 0.3)
    sfx(t0 + 0.0, "whoosh", 0.5)
    sfx(t0 + 0.78, "splash", 0.9)
    sfx(t0 + 0.8, "thud", 0.6)


# ---- 31  "The walls are": macro slide along slimy wall
@S(31, 80, 83, "The walls are: macro glide along the slick wall, drips")
def s31(t0, t1):
    town("night", tide=0.6)
    Mw = mat("tide", hexc("#2f8f2a"), 0.12, emit=hexc("#3fae20"), estr=0.28, alpha=0.62)
    for i in range(5):
        x = -2.5 + i * 1.3
        d = sphere(f"dr{i}", 0.18, (x, 54.8, 6.5), Mw, (1, 1, 2.0), seg=8)
        d.keyframe_insert("location", frame=F(t0 + 0.1 * i))
        d.location = (x, 54.8, 1.0)
        d.keyframe_insert("location", frame=F(t0 + 0.5 + 0.1 * i))
    cam = Cam()
    cam.key(t0, (-6, 51.5, 4.5), (-2, 55.8, 4.0), lens=36, focus=(-2, 55.8, 4.0), fstop=2.2)
    cam.key(t1, (6, 51.5, 5.0), (2, 55.8, 4.5), lens=36, focus=(2, 55.8, 4.5), fstop=2.2, ease="EASE_IN_OUT")
    cam.handheld(0.4)
    sfx(t0 + 0.1, "drip", 0.8)
    sfx(t0 + 0.4, "squelch", 0.6)


# ---- 32  "slick,": Leah's hand slips
@S(32, 83, 84, "slick: Leah's hand slides down the wall")
def s32(t0, t1):
    town("night", tide=0.6)
    l = leah(t0, t1, "worried", loc=(0, wall_r(3) - 1.25, 0), rot=180)
    l.pose(t0, armL=(172, 6), armR=(172, 6), torso=(0, -4, 0))
    l.pose(t0 + 0.35, armL=(172, 6), armR=(172, 6))
    l.pose(t1, armL=(120, 6), armR=(125, 6), legL=(20, 4), legR=(10, -4))
    l.face(t0 + 0.3, "scared")
    cam = Cam()
    cam.key(t0, (-6.5, 52.5, 6.0), (0, 56, 5.8), lens=34, focus=(0, 56, 5.8), fstop=2.4)
    cam.key(t1, (-5.0, 52.8, 5.0), (0, 56, 4.8), lens=40, focus=(0, 56, 4.8), fstop=2.4, ease="EASE_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.3, "squeak", 0.8)
    sfx(t0 + 0.4, "gasp", 0.4)


# ---- 33  "and every year the": tide lines stack up the wall, crane up
@S(33, 84, 88, "and every year: tide marks pop up the wall, crane up")
def s33(t0, t1):
    town("night", tide=0.8, tide_flow_t=(t0, t1))
    Ml = emitm("#9bff4a", 2.2)
    for i, z in enumerate((2.0, 5.0, 9.0, 14.0, 20.0, 27.0, 35.0)):
        ln = box(f"tl{i}", (16, 0.4, 0.45), (0, 55.6, z), Ml, 0.0)
        tp = t0 + 0.1 + i * 0.26
        ln.scale = (0.01, 1, 1)
        ln.keyframe_insert("scale", frame=F(tp))
        ln.scale = (1, 1, 1)
        ln.keyframe_insert("scale", frame=F(tp + 0.18))
        sfx(tp, "click", 0.5)
    cam = Cam()
    cam.key(t0, (-5, 44, 1.8), (0, 56, 4), lens=24, focus=(0, 56, 4), fstop=6)
    cam.key(t1, (5, 42, 30), (0, 56, 34), lens=22, focus=(0, 56, 34), fstop=6, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0, "rise", 0.5)


# ---- 34  "tide rises": tide surges, wide pull-out
@S(34, 88, 90, "the tide rises: the whole floor surges up, wide pull-back")
def s34(t0, t1):
    town("night", tide=(t0, 1.0, t1, 6.5), tide_flow_t=(t0, t1, 5.0))
    cam = Cam()
    cam.key(t0, (0, -26, 4.5), (0, 8, 6), lens=22, focus=(0, 8, 6), fstop=10)
    cam.key(t1, (0, -44, 12), (0, 6, 7), lens=20, focus=(0, 6, 7), fstop=10, ease="EASE_IN_OUT")
    shk(cam, 0.5)
    sfx(t0 + 0.0, "rise", 0.9)
    sfx(t0 + 0.2, "splash", 0.7)
    sfx(t0 + 0.5, "rumble", 0.6)


# ---- 35  "higher.": aerial, tide glowing
@S(35, 90, 91, "higher: high aerial looking down at the glowing tide")
def s35(t0, t1):
    town("night", tide=(t0, 6.5, t1, 9.0), tide_flow_t=(t0, t1, 4.0))
    cam = Cam()
    cam.key(t0, (0, -30, 62), (0, 4, 6), lens=22, focus=(0, 4, 6), fstop=10)
    cam.key(t1, (0, -20, 76), (0, 4, 4), lens=22, focus=(0, 4, 4), fstop=10, ease="EASE_OUT")
    cam.crash(t0, 22, 17, 0.4)
    cam.handheld(0.6)
    sfx(t0, "boom", 0.5)
    sfx(t0 + 0.2, "whoosh", 0.7)


# ---- 36  "So at dawn,": dawn light, Leah at the foot of the wall
@S(36, 91, 94, "So at dawn: warm light, Leah at the foot of the wall, crane")
def s36(t0, t1):
    town("dawn", tide=(t0, 3.0, t1, 0.4), tide_flow_t=(t0, t1), crack=1.4)
    l = leah(t0, t1, "determined", loc=(0, wall_r(0) - 4.0, 0), rot=180)
    l.pose(t0, armL=(5, 6), armR=(5, 6), head=(0, -10, 0))
    cam = Cam()
    cam.key(t0, (-8, 36, 1.4), (0, 53, 6), lens=22, focus=(0, 53, 6), fstop=6)
    cam.key(t1, (-4, 34, 14), (0, 53, 8), lens=20, focus=(0, 53, 8), fstop=6, ease="EASE_IN_OUT")
    cam.handheld(0.6)
    sfx(t0, "birds" if False else "wind", 0.4)
    sfx(t0 + 0.4, "sparkle", 0.4)


# ---- 37  "Leah took a rope": rope coil to her shoulder
@S(37, 94, 99, "Leah took a rope: the coil of rope rises to her shoulder")
def s37(t0, t1):
    town("dawn", tide=0.3, tide_flow_t=(t0, t1), crack=1.4)
    l = leah(t0, t1, "determined", loc=(0, 40.0, 0), rot=180)
    l.pose(t0, armL=(5, 6), armR=(5, 6))
    l.act(w(96), "reach", expr="determined")
    l.pose(w(97) + 0.2, armR=(150, 20), armL=(60, 10), head=(0, 6, 0))
    Mr = M("#c8a36a", 0.8)
    coil = empty("coil", (0.8, 38.6, 0.4))
    for i in range(4):
        cyl(f"coil{i}", 0.7, 0.28, (0, 0, i * 0.3), Mr, verts=18, parent=coil)
    coil.keyframe_insert("location", frame=F(w(96)))
    coil.location = (1.4, 39.0, 5.2)
    coil.keyframe_insert("location", frame=F(w(97) + 0.25))
    coil.scale = (1, 1, 1)
    cam = Cam()
    cam.orbit(t0, t1, (0, 40, 3.6), 7.5, 150, 215, pitch=2, lens=30, fstop=3.0)
    cam.handheld(0.5)
    sfx(w(96) + 0.05, "rope", 0.9)
    sfx(w(97) + 0.2, "thud", 0.5)


# ---- 38  "and started climbing.": Leah climbs, crane up with her
@S(38, 99, 101, "and started climbing: Leah climbs fast, camera craning with her")
def s38(t0, t1):
    town("dawn", tide=0.3, crack=1.4)
    l = leah(t0, t1, "determined", loc=(0, 52, 2), rot=180)
    climb(l, t0, t1, 2.0, 26.0, x=0.0)
    rope_line("rope38", (0.2, 56.4, 82), (0.2, 56.9, 0.5), 0.14)
    cam = Cam()
    cam.key(t0, (7, 44, 3.0), (0, 55, 5), lens=26, focus=(0, 55, 5), fstop=5)
    cam.key(t1, (7, 44, 28), (0, 55, 30), lens=26, focus=(0, 55, 30), fstop=5, ease="EASE_IN_OUT")
    cam.handheld(0.8)
    sfx(t0 + 0.0, "rope", 0.8)
    sfx(t0 + 0.2, "grunt", 0.4)
    sfx(t0 + 0.5, "footsteps", 0.4)


# ---- 39  "Then her voice": Eli listens, looks up
@S(39, 101, 104, "Then her voice: Eli at the foot of the wall, hand to ear, looks up")
def s39(t0, t1):
    town("dawn", tide=0.3, tide_flow_t=(t0, t1), crack=1.4)
    e = eli(t0, t1, "lookup", loc=(0, 48, 0), rot=180)
    e.pose(t0, head=(0, -28, 0), armR=(120, -35), armL=(5, 6))
    l = leah(t0, t1, "happy", loc=(0.0, wall_r(60) - 1.25, 60), rot=180)
    l.pose(t0, armL=(170, 8), armR=(170, 8), legL=(60, 4), legR=(60, 4))
    rope_line("rope39", (0.2, 56.0, 82), (0.2, 57.0, 0.5), 0.14)
    cam = Cam()
    cam.key(t0, (6, 40.0, 2.0), (0, 52, 28), lens=20, focus=(0, 52, 20), fstop=8)
    cam.key(t1, (4, 41.5, 3.0), (0, 53, 42), lens=18, focus=(0, 53, 30), fstop=8, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.3, "wind", 0.5)


# ---- 40  "echoed down.": glowing echo rings roll down the dome
@S(40, 104, 106, "echoed down: echo rings fall toward the camera")
def s40(t0, t1):
    town("dawn", tide=0.3, tide_flow_t=(t0, t1), crack=1.4, houses=False)
    Me = mat("echo", (1, 0.9, 0.6), 0.5, emit=(1.0, 0.85, 0.5), estr=3.0, alpha=0.55)
    for i in range(6):
        r = band(f"ring{i}", 3.0, 0.7, (0, 0, 150), Me)
        ts = t0 + 0.12 * i
        r.scale = (0.2, 0.2, 1)
        r.keyframe_insert("scale", frame=F(ts))
        r.keyframe_insert("location", frame=F(ts))
        r.scale = (7.0, 7.0, 1)
        r.location = (0, 0, 24)
        r.keyframe_insert("scale", frame=F(ts + 1.1))
        r.keyframe_insert("location", frame=F(ts + 1.1))
        r.scale = (0.01, 0.01, 0.01)
        r.keyframe_insert("scale", frame=F(ts + 1.2))
    cam = Cam()
    cam.key(t0, (0, -8, 4.0), (0, 0, 120), lens=22, focus=(0, 0, 60), fstop=10)
    cam.key(t1, (0, -6, 5.0), (0, 0, 100), lens=22, focus=(0, 0, 60), fstop=10, ease="EASE_IN_OUT")
    cam.crash(t0, 22, 28, 0.3)
    cam.handheld(0.5)
    sfx(t0 + 0.0, "echo", 1.0)
    sfx(t0 + 0.5, "echo", 0.6)


# ---- 41  "The light is real!": Leah high up, turns, arms wide
@S(41, 106, 110, "The light is real: Leah on the wall facing us, arms wide, glow")
def s41(t0, t1):
    town("dawn", tide=0.3, crack=1.7, houses=False)
    l = leah(t0, t1, "joy", loc=(0.0, wall_r(66) - 1.9, 66), rot=0)
    l.pose(t0, legL=(55, 6), legR=(40, -6), armL=(150, 10), armR=(150, 10), torso=(0, -8, 0))
    l.act(w(108), "cheer", expr="joy")
    lips(l, t0, t1, "shout")
    rope_line("rope41", (0.2, 55.0, 90), (0.2, 56.0, 40), 0.14)
    sparkle_on("lr", (0, 52.5, 70), w(109), 2.2, 14, seed=5)
    tgt = (0, wall_r(66) - 1.9, 69)
    cam = Cam()
    cam.key(t0, (9, 40, 62), tgt, lens=30, focus=tgt, fstop=3.0)
    cam.key(t1, (-6, 42.5, 70), up(tgt, 0.6), lens=32, focus=tgt, fstop=3.0, ease="EASE_IN_OUT")
    cam.crash(w(109), 30, 20, 0.14)
    cam.handheld(0.7)
    sfx(w(108), "sparkle", 0.9)
    sfx(w(109) - 0.02, "boom", 0.4)
    sfx(w(109), "ding", 0.7)


# ---- 42  "Everyone cheered.": the crowd cheers, confetti
@S(42, 110, 112, "Everyone cheered: crowd cheering, confetti, crane up")
def s42(t0, t1):
    town("dawn", tide=0.2, tide_flow_t=(t0, t1), crack=1.5)
    src = folk_src("CH42", t0, t1, [0, 3, 5, 8], "cheer", seed=6, spread=2.4)
    folk(src, 7, (-22, 22), (-8, 14), face=(0, -30), seed=10, jit=25)
    e = eli(t0, t1, "joy", loc=(-3, -9, 0))
    e.act(t0, "cheer", expr="joy")
    e.jump(t0 + 0.2, 1.4, 0.45)
    confetti("cf", (0, 0, 10), (14, 10, 6), t0 + 0.25, 1.6, 70, seed=4, fall=14)
    cam = Cam()
    cam.key(t0, (0, -22, 1.8), (0, 4, 4.5), lens=24, focus=(0, 4, 4.5), fstop=5)
    cam.key(t1, (0, -26, 12), (0, 4, 12), lens=22, focus=(0, 4, 12), fstop=5, ease="EASE_IN_OUT")
    cam.handheld(0.8)
    sfx(t0, "cheer", 1.0)
    sfx(t0 + 0.2, "confetti", 0.8)


# ---- 43  "At sunset": light fades, orange
@S(43, 112, 114, "At sunset: the beam fades orange, slow tilt")
def s43(t0, t1):
    o = town("dusk", tide=0.3, crack=1.0)
    cam = Cam()
    cam.key(t0, (0, -26, 6), (0, 6, 40), lens=22, focus=(0, 6, 40), fstop=10)
    cam.key(t1, (0, -26, 9), (0, 6, 70), lens=20, focus=(0, 6, 70), fstop=10, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "wind", 0.5)
    sfx(t0 + 0.1, "descend" if False else "rise", 0.3)


# ---- 44  "she slid back,": Leah slides down fast, camera falls with her
@S(44, 114, 117, "she slid back: Leah slides down the rope, camera drops with her")
def s44(t0, t1):
    town("dusk", tide=0.3, crack=0.9)
    l = leah(t0, t1, "scream", loc=(0, wall_r(70) - 1.25, 70), rot=180)
    l.pose(t0, armL=(170, 8), armR=(170, 8), legL=(60, 4), legR=(60, 4))
    ln = [(t0, 70.0), (t0 + 0.5, 62.0), (t0 + 0.7, 26.0), (t1 - 0.5, 8.0), (t1, 3.0)]
    for t, z in ln:
        l.pose(t, interp="LINEAR", loc=(0, wall_r(z) - 1.25, z), rot=180)
    l.pose(t0 + 0.5, armL=(140, 40), armR=(100, 60), legL=(30, 20), legR=(20, -20))
    l.pose(t1 - 0.3, armL=(60, 40), armR=(70, 50), legL=(10, 10), legR=(5, -10))
    rope_line("rope44", (0.2, 56.0, 80), (0.2, 57.0, 0.5), 0.14)
    cam = Cam()
    cam.key(t0, (7, 44, 70), (0, 55, 68), lens=28, focus=(0, 55, 68), fstop=4.0)
    cam.key(t0 + 0.6, (7, 44, 60), (0, 55, 58), lens=28, focus=(0, 55, 58), fstop=4.0)
    cam.key(t1, (6, 46, 6), (0, 55, 4), lens=26, focus=(0, 55, 4), fstop=4.0, ease="EASE_IN_OUT")
    shk(cam, 0.8)
    sfx(t0 + 0.4, "rope", 1.0)
    sfx(t0 + 0.6, "whoosh", 1.0)
    sfx(t0 + 0.7, "scream_kid", 0.6)
    sfx(t1 - 0.1, "thud", 0.8)


# ---- 45  "shaking.": Leah trembles
@S(45, 117, 118, "shaking: Leah, pale, trembling on the ground")
def s45(t0, t1):
    town("cold", tide=0.3)
    l = leah(t0, t1, "scared", loc=(0, -6, 0), rot=0)
    l.pose(t0, armL=(40, 20), armR=(40, 20), torso=(0, 14, 0), head=(0, 18, 0), hipz=-0.9,
           legL=(75, 3), legR=(75, -3))
    tremble(l, 1.6)
    fp = (0, -6, 3.4)
    cam = Cam()
    cam.key(t0, (1.5, -11, 3.5), fp, lens=36, focus=fp, fstop=2.2)
    cam.key(t1, (0.8, -9.0, 3.2), fp, lens=40, focus=fp, fstop=2.0, ease="EASE_OUT")
    shk(cam, 0.35)
    sfx(t0, "shiver", 0.9)
    sfx(t0 + 0.4, "wind", 0.4)


# ---- 46  "It's not a stomach,": Leah speaks, dutch angle
@S(46, 118, 122, "It's not a stomach: Leah speaks, slow push, dutch angle")
def s46(t0, t1):
    town("cold", tide=0.3, tide_flow_t=(t0, t1))
    l = leah(t0, t1, "worried", loc=(0, -6, 0), rot=0)
    l.pose(t0, armL=(40, 20), armR=(40, 20), torso=(0, 8, 0), head=(0, 10, 0))
    lips(l, t0, t1)
    tremble(l, 0.5)
    e = eli(t0, t1, "worried", loc=(-5.2, -8, 0), rot=-18)
    fp = (0, -6, 4.6)
    cam = Cam()
    cam.key(t0, (-1.5, -13, 4.4), fp, lens=34, focus=fp, fstop=2.4, roll=-6)
    cam.key(t1, (0.5, -9.2, 4.7), fp, lens=38, focus=fp, fstop=2.2, roll=-9, ease="EASE_IN_OUT")
    cam.handheld(0.4)
    sfx(t0, "wind", 0.5)


# ---- 47  "she whispered.": close on Leah's face
@S(47, 122, 124, "she whispered: extreme close on Leah's face, Eli leans in")
def s47(t0, t1):
    town("cold", tide=0.3)
    l = leah(t0, t1, "worried", loc=(0, -6, 0), rot=0)
    l.pose(t0, torso=(0, 4, 0), head=(0, 4, 0))
    l.talk(t0, t1, words=V.span(t0, t1), open_m="o", wide_m="talk", rest="frown")
    tremble(l, 0.4)
    e = eli(t0, t1, "worried", loc=(-3.0, -7.4, 0), rot=-40)
    e.pose(t0, head=(25, 10, 0), torso=(0, 18, 0))
    fp = (0, -6.6, 4.9)
    cam = Cam()
    cam.key(t0, (0.5, -9.8, 5.0), fp, lens=48, focus=fp, fstop=1.8)
    cam.key(t1, (0.3, -8.6, 5.0), fp, lens=52, focus=fp, fstop=1.8, ease="EASE_OUT")
    cam.handheld(0.3)
    sfx(t0 + 0.1, "whisper", 0.8)
    sfx(t0 + 0.3, "heartbeat", 0.8)


# ---- 48  "It's a throat.": the walls ripple (swallow) and the camera pulls back
@S(48, 124, 127, "It's a throat: walls ripple, camera pulls back and rises, crash zoom")
def s48(t0, t1):
    o = town("alarm", tide=0.6, tide_flow_t=(t0, t1))
    pulse(o.shell, [t0 + 0.2, t0 + 0.75, t0 + 1.3], 0.05, 0.4)
    cam = Cam()
    cam.key(t0, (0, -10, 3.5), (0, 0, 20), lens=24, focus=(0, 0, 20), fstop=8)
    cam.key(t1, (0, -44, 30), (0, 0, 70), lens=20, focus=(0, 0, 70), fstop=10, ease="EASE_IN_OUT")
    cam.crash(w(126) - 0.05, 20, 14, 0.22)
    shk(cam, 0.5)
    sfx(t0, "rumble", 1.0)
    sfx(t0 + 0.2, "gulp", 1.0)
    sfx(w(126), "boom", 0.9)


# ---- 49  "The tide isn't acid,": Leah's hand in the tide, unharmed
@S(49, 127, 131, "The tide isn't acid: Leah dips a boot in the tide, comes out fine")
def s49(t0, t1):
    town("cold", tide=1.0, tide_flow_t=(t0, t1))
    l = leah(t0, t1, "smug", loc=(0, -6, 0), rot=0)
    l.pose(t0, armR=(60, -8), armL=(10, 8), torso=(0, 14, 0), head=(0, 18, 0))
    l.pose(t0 + 0.5, armR=(20, -8))
    l.pose(w(129), armR=(95, -10))
    lips(l, t0, t1)
    e = eli(t0, t1, "gasp", loc=(-4.4, -7.8, 0), rot=-20)
    e.act(t0, "recoil", expr="gasp")
    bt = boot_src()
    hb = instance("dip_boot", bt, (1.3, -8.0, 1.2), (0.7,) * 3, None, (180, 0, 30))
    hb.keyframe_insert("location", frame=F(t0 + 0.5))
    hb.location = (1.3, -8.0, 4.0)
    hb.keyframe_insert("location", frame=F(w(129) + 0.2))
    cam = Cam()
    cam.key(t0, (4.5, -13, 3.0), (1, -7.5, 2.0), lens=34, focus=(1, -7.5, 2.0), fstop=2.6)
    cam.key(t1, (2.0, -10.5, 4.0), (0.5, -7, 3.6), lens=36, focus=(0.5, -7, 3.6), fstop=2.6, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0 + 0.4, "splash", 0.8)
    sfx(w(129), "sparkle", 0.6)
    sfx(w(129) - 0.1, "ding", 0.5)


# ---- 50  "it's the beast": a huge shape bulges the wall
@S(50, 131, 134, "it's the beast: a giant bulge presses in through the wall, red alarm")
def s50(t0, t1):
    town("alarm", tide=1.0, tide_flow_t=(t0, t1), houses=True)
    bl = sphere("bulge", 22, (0, 76, 38), flesh("wall", "#c4505f", "#7a1a2e"), seg=32)
    bl.scale = (0.2, 0.2, 0.2)
    bl.keyframe_insert("scale", frame=F(t0))
    bl.scale = (1.0, 1.0, 1.0)
    bl.keyframe_insert("scale", frame=F(t1))
    cam = Cam()
    cam.key(t0, (0, 20, 3.0), (0, 56, 34), lens=20, focus=(0, 56, 34), fstop=8)
    cam.key(t1, (0, 14, 5.0), (0, 56, 40), lens=18, focus=(0, 56, 40), fstop=8, ease="EASE_IN")
    cam.crash(w(133), 20, 14, 0.25)
    shk(cam, 0.8)
    sfx(t0, "growl", 1.0)
    sfx(t0 + 0.3, "heartbeat", 0.9)
    sfx(w(133), "boom", 0.9)


# ---- 51  "gagging.": the tide heaves up in a surge
@S(51, 134, 135, "gagging: the tide heaves, wave surges, violent shake")
def s51(t0, t1):
    o = town("alarm", tide=(t0, 3.0, t1, 8.0), tide_flow_t=(t0, t1, 6.0))
    pulse(o.shell, [t0 + 0.05, t0 + 0.65], 0.06, 0.35)
    Mw = mat("tide", hexc("#2f8f2a"), 0.12, emit=hexc("#3fae20"), estr=0.28, alpha=0.62)
    wv = box("heave", (60, 8, 9), (0, 26, 5), Mw, 1.2)
    wv.keyframe_insert("location", frame=F(t0))
    wv.location = (0, -12, 6)
    wv.keyframe_insert("location", frame=F(t1))
    cam = Cam()
    cam.key(t0, (0, -26, 5.0), (0, 8, 7), lens=22, focus=(0, 8, 7), fstop=8)
    cam.key(t1, (0, -28, 8.5), (0, 4, 8), lens=22, focus=(0, 4, 8), fstop=8, ease="EASE_IN")
    shk(cam, 1.4)
    sfx(t0, "retch", 1.0)
    sfx(t0 + 0.2, "splash", 1.0)
    sfx(t0 + 0.4, "boom", 0.6)


# ---- 52  "For a hundred years": tally marks on the wall
@S(52, 135, 139, "For a hundred years: tracking along a wall of tally marks")
def s52(t0, t1):
    town("cold", tide=0.5, tide_flow_t=(t0, t1), houses=False)
    Mt = M("#f4ecd8", 0.6)
    n = 0
    for row in range(5):
        for g in range(8):
            x = -7.0 + g * 1.9
            for k in range(4):
                box(f"tm{row}{g}{k}", (0.12, 0.1, 1.0), (x + k * 0.22, 55.6, 3.0 + row * 1.5), Mt, 0.0)
            box(f"tms{row}{g}", (0.9, 0.1, 0.12), (x + 0.33, 55.58, 3.0 + row * 1.5), Mt, 0.0, rot=(0, 50, 0))
    pop_text("t100", "100", (0, 50.5, 9.5), w(138), 4.5, "#ffffff", dur=t1 - w(138) - 0.05)
    cam = Cam()
    cam.key(t0, (-12, 47.5, 5.5), (-6, 55.6, 5.5), lens=28, focus=(-6, 55.6, 5.5), fstop=3.2)
    cam.key(t1, (10, 47.5, 6.0), (4, 55.6, 6.0), lens=28, focus=(4, 55.6, 6.0), fstop=3.2, ease="EASE_IN_OUT")
    cam.handheld(0.5)
    sfx(t0, "scratch", 0.7)
    sfx(t0 + 0.4, "scratch", 0.6)
    sfx(w(138), "boom", 0.6)


# ---- 53  "it has been trying": ceiling heaves, dust rains down
@S(53, 139, 144, "it has been trying: dome heaves, debris falls, roll")
def s53(t0, t1):
    o = town("alarm", tide=1.5, tide_flow_t=(t0, t1))
    pulse(o.shell, [t0 + 0.4, t0 + 1.5, t0 + 2.6, t0 + 3.7], 0.045, 0.45)
    debris("db53", (0, 6, 38), (16, 16, 12), t0 + 0.2, 1.8, 22, seed=3, fall=36, size=0.9)
    cam = Cam()
    cam.key(t0, (0, -22, 3.0), (0, 4, 70), lens=18, focus=(0, 4, 70), fstop=10, roll=0)
    cam.key(t1, (0, -18, 6.0), (0, 4, 110), lens=16, focus=(0, 4, 110), fstop=10, roll=8, ease="EASE_IN_OUT")
    shk(cam, 0.8)
    sfx(t0 + 0.2, "creak", 1.0)
    sfx(t0 + 0.5, "rumble", 1.0)
    sfx(t0 + 1.6, "growl", 0.8)


# ---- 54  "to cough us out.": COUGH!
@S(54, 144, 147, "to cough us out: the town jumps, COUGH pops, crash out")
def s54(t0, t1):
    o = town("alarm", tide=(t0, 1.5, t1, 5.0), tide_flow_t=(t0, t1, 5.0))
    pulse(o.shell, [t0 + 0.15, t0 + 0.9], 0.07, 0.3)
    src = folk_src("SC54", t0, t1, [0, 3, 6, 9], "cling", seed=2, spread=2.2)
    fl = folk(src, 6, (-20, 20), (-6, 12), face=(0, -30), seed=7, jit=20)
    for f in fl:
        hop(f, t0 + 0.15, 2.2, 0.5)
        hop(f, t0 + 0.9, 1.6, 0.45)
    pop_text("cough", "COUGH!", (0, -12, 15), w(145), 4.6, "#ff4a3a", dur=t1 - w(145) - 0.05)
    debris("db54", (0, 10, 26), (24, 14, 10), t0 + 0.15, 1.5, 24, seed=6, fall=26, size=0.9)
    cam = Cam()
    cam.key(t0, (0, -16, 3.5), (0, 8, 5), lens=24, focus=(0, 8, 5), fstop=8)
    cam.key(t1, (0, -40, 11), (0, 8, 11), lens=20, focus=(0, 8, 11), fstop=8, ease="EASE_OUT")
    cam.crash(t0 + 0.12, 24, 15, 0.2)
    shk(cam, 1.3)
    sfx(t0 + 0.12, "cough", 1.0)
    sfx(t0 + 0.12, "boom", 1.0)
    sfx(t0 + 0.9, "cough", 0.9)
    sfx(t0 + 0.2, "splash", 0.8)


# ---- 55  "And we keep hooking": anchor hooks into the wall
@S(55, 147, 151, "And we keep hooking: a hand drives an anchor into the wall")
def s55(t0, t1):
    town("alarm", tide=0.9, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "determined", loc=(-1.6, wall_r(10) - 1.9, 10.0), rot=180)
    e.pose(t0, armL=(160, 8), armR=(120, 10), legL=(60, 4), legR=(60, 4))
    e.pose(w(150) - 0.2, armR=(170, 6))
    e.pose(w(150) + 0.1, armR=(160, 6))
    an = anchor_src()
    a = instance("hook_anchor", an, (1.2, 53.5, 14.5), (1.0,) * 3, None, (0, 0, 0))
    a.rotation_euler = (0, math.radians(-90), math.radians(90))
    a.keyframe_insert("location", frame=F(t0))
    a.keyframe_insert("rotation_euler", frame=F(t0))
    a.location = (1.2, 55.9, 14.5)
    a.keyframe_insert("location", frame=F(w(150)))
    a.location = (1.2, 56.5, 14.5)
    a.keyframe_insert("location", frame=F(w(150) + 0.08))
    rope_line("hookrope", (1.2, 53.5, 14.5), (-1.2, 51.0, 6), 0.12)
    cam = Cam()
    cam.key(t0, (-6, 46, 13), (0, 55, 13.5), lens=34, focus=(0, 55, 13.5), fstop=2.8)
    cam.key(t1, (3.0, 49, 14.8), (1.2, 56, 14.5), lens=40, focus=(1.2, 56, 14.5), fstop=2.4, ease="EASE_IN_OUT")
    cam.crash(w(150), 40, 30, 0.14)
    shk(cam, 0.3)
    sfx(t0 + 0.1, "rope", 0.6)
    sfx(w(150), "hammer", 1.0)
    sfx(w(150) + 0.05, "squelch", 1.0)


# ---- 56  "ourselves in deeper.": dozens hang from hooks, crane back
@S(56, 151, 154, "ourselves in deeper: dozens cling on hooked chains, camera cranes back")
def s56(t0, t1):
    o = town("alarm", tide=1.2, tide_flow_t=(t0, t1), houses=False)
    src = folk_src("CL56", t0, t1, [0, 2, 4, 7], "cling", seed=4, spread=0.9)
    pts = []
    rnd = random.Random(5)
    for z in (4, 10, 17, 25, 33, 41, 50):
        for x in (-9, -3, 4, 10):
            pts.append((x + rnd.uniform(-1, 1), wall_r(z) - 2.6, z + rnd.uniform(0, 2)))
    folk(src, len(pts), None, None, face=(0, 0), pts=pts, jit=8, scale=0.9)
    an = anchor_src()
    for i, (x, y, z) in enumerate(pts[::2]):
        a = instance(f"ha{i}", an, (x, y + 1.2, z + 7), (0.8,) * 3, None, (0, 0, 0))
        a.rotation_euler = (0, math.radians(-90), math.radians(90))
        rope_line(f"hr{i}", (x, y + 1.2, z + 6.0), (x, y + 0.4, z + 3.2), 0.1, "#6a5a3a")
    cam = Cam()
    cam.key(t0, (0, 34, 18), (0, 55, 24), lens=24, focus=(0, 55, 24), fstop=7)
    cam.key(t1, (0, 14, 28), (0, 55, 30), lens=22, focus=(0, 55, 30), fstop=7, ease="EASE_IN_OUT")
    shk(cam, 0.4)
    sfx(t0, "clink", 0.8)
    sfx(t0 + 0.3, "squelch", 0.8)
    sfx(t0 + 0.7, "squelch", 0.8)
    sfx(t0 + 1.0, "crowd", 0.5)


# ---- 57  "The mayor smiled.": the mayor, up-lit green
@S(57, 154, 157, "The mayor smiled: low push on the mayor, green under-light")
def s57(t0, t1):
    town("alarm", tide=0.5, tide_flow_t=(t0, t1))
    m = mayor(t0, t1, "neutral")
    m.pose(t0, loc=(0, -6, 0), rot=0)
    m.face(w(156) - 0.1, "joy")
    m.act(w(156) - 0.1, "cross", expr="joy")
    src = folk_src("SK57", t0, t1, [1, 2, 3, 4], "cling", seed=9, spread=2.0)
    folk(src, 5, (-14, 14), (2, 12), face=(0, -30), seed=3, jit=15)
    light("mayor_g", "POINT", (0, -7.5, 0.4), 2500, (0.5, 1.0, 0.25), 0.8, target=(0, -6, 4))
    tgt = (0, -6, 4.8)
    cam = Cam()
    cam.push(t0, t1, tgt, 8.5, 4.9, yaw=-14, pitch=-15, lens=30, yaw1=8, pitch1=-8, fstop=2.4)
    cam.handheld(0.3)
    sfx(t0 + 0.2, "rumble", 0.6)
    sfx(w(156), "zombie", 0.5)


# ---- 58  "Then we hold": hands on the rope
@S(58, 157, 160, "Then we hold: close on gripping hands, tremor")
def s58(t0, t1):
    town("alarm", tide=0.6, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "determined", loc=(0, wall_r(8) - 1.9, 8.0), rot=180)
    e.pose(t0, armL=(172, 6), armR=(172, 6), legL=(50, 4), legR=(50, 4))
    tremble(e, 1.0)
    Mr = M("#c8a36a", 0.8)
    cyl("rope58", 0.28, 40, (0, wall_r(8) - 1.2, 22), Mr, verts=10)
    tgt = (0, wall_r(8) - 1.6, 12.2)
    cam = Cam()
    cam.key(t0, (4.5, 49.0, 13), tgt, lens=40, focus=tgt, fstop=2.0)
    cam.key(t1, (2.0, 50.5, 12.6), tgt, lens=44, focus=tgt, fstop=2.0, ease="EASE_IN")
    shk(cam, 0.4)
    sfx(t0, "rope", 0.8)
    sfx(t0 + 0.4, "creak", 0.8)


# ---- 59  "tighter.": white knuckles, crash zoom
@S(59, 160, 161, "tighter: extreme close on knuckles, crash zoom, heartbeat")
def s59(t0, t1):
    town("alarm", tide=0.6, tide_flow_t=(t0, t1))
    e = eli(t0, t1, "terror", loc=(0, wall_r(8) - 1.9, 8.0), rot=180)
    e.pose(t0, armL=(172, 6), armR=(172, 6), legL=(50, 4), legR=(50, 4))
    tremble(e, 1.4)
    cyl("rope59", 0.28, 40, (0, wall_r(8) - 1.2, 22), M("#c8a36a", 0.8), verts=10)
    tgt = (0, wall_r(8) - 1.5, 12.4)
    cam = Cam()
    cam.key(t0, (2.4, 50.0, 12.8), tgt, lens=44, focus=tgt, fstop=1.8)
    cam.key(t1, (1.0, 51.4, 12.5), tgt, lens=50, focus=tgt, fstop=1.8, ease="EASE_IN")
    cam.crash(t0 + 0.05, 44, 70, 0.5)
    shk(cam, 0.6)
    sfx(t0, "heartbeat", 1.0)
    sfx(t0 + 0.45, "heartbeat", 1.0)
    sfx(t0 + 0.1, "creak", 0.8)


# ---- 60  "Tonight the": first tremors, dust
@S(60, 161, 163, "Tonight the: wide, first tremors, dust sprinkles, lamps sway")
def s60(t0, t1):
    o = town("alarm", tide=1.4, tide_flow_t=(t0, t1))
    pulse(o.shell, [t0 + 0.4], 0.02, 0.4)
    debris("db60", (0, 20, 30), (20, 16, 10), t0 + 0.2, 1.0, 12, seed=1, fall=30, size=0.6)
    cam = Cam()
    cam.key(t0, (0, -30, 5.0), (0, 8, 8), lens=22, focus=(0, 8, 8), fstop=9)
    cam.key(t1, (0, -32, 6.5), (0, 8, 10), lens=22, focus=(0, 8, 10), fstop=9, ease="EASE_IN")
    shk(cam, 0.7)
    sfx(t0, "rumble", 1.0)
    sfx(t0 + 0.5, "creak", 0.7)


# ---- 61  "walls are shaking": ribs rattle, lateral truck, shake
@S(61, 163, 166, "walls are shaking: houses tilt, bones rattle, truck sideways")
def s61(t0, t1):
    o = town("alarm", tide=1.8, tide_flow_t=(t0, t1, 4.0))
    pulse(o.shell, [t0 + 0.2, t0 + 0.55], 0.045, 0.3)
    for h in o.houses:
        noise(h, "rotation_euler", 0, 0.05, 2.5)
        noise(h, "rotation_euler", 1, 0.05, 2.1)
    debris("db61", (0, 24, 26), (26, 16, 10), t0 + 0.1, 1.3, 20, seed=2, fall=26, size=0.8)
    cam = Cam()
    cam.key(t0, (-22, -26, 6), (-6, 12, 9), lens=22, focus=(-6, 12, 9), fstop=9)
    cam.key(t1, (22, -26, 7), (6, 12, 9), lens=22, focus=(6, 12, 9), fstop=9, ease="EASE_IN_OUT")
    shk(cam, 1.0)
    sfx(t0, "rumble", 1.0)
    sfx(t0 + 0.3, "boom", 0.7)
    sfx(t0 + 0.6, "creak", 0.7)


# ---- 62  "harder.": houses collapse
@S(62, 166, 167, "harder: biggest quake, houses tumble, debris, boom")
def s62(t0, t1):
    o = town("alarm", tide=(t0, 1.8, t1, 3.4), tide_flow_t=(t0, t1, 6.0))
    pulse(o.shell, [t0 + 0.1, t0 + 0.6], 0.07, 0.3)
    for k, h in enumerate(o.houses):
        sc = h.scale[0]
        h.keyframe_insert("rotation_euler", frame=F(t0))
        h.keyframe_insert("location", frame=F(t0))
        r0 = h.rotation_euler.copy()
        h.rotation_euler = (r0[0] + math.radians(18 * (1 if k % 2 else -1)), r0[1] + math.radians(12), r0[2])
        h.location = (h.location[0], h.location[1], -2.2)
        h.keyframe_insert("rotation_euler", frame=F(t1))
        h.keyframe_insert("location", frame=F(t1))
    debris("db62", (0, 20, 30), (26, 18, 14), t0, 1.0, 36, seed=8, fall=32, size=1.0)
    cam = Cam()
    cam.key(t0, (0, -22, 4.0), (0, 8, 8), lens=20, focus=(0, 8, 8), fstop=9, roll=-4)
    cam.key(t1, (0, -26, 7.0), (0, 8, 10), lens=18, focus=(0, 8, 10), fstop=9, roll=6, ease="EASE_IN")
    shk(cam, 1.8)
    sfx(t0, "boom", 1.0)
    sfx(t0 + 0.1, "crash", 0.9)
    sfx(t0 + 0.3, "thud", 0.8)


# ---- 63  "Something enormous": the ceiling bulges down
@S(63, 167, 170, "Something enormous: an enormous shape presses down the dome")
def s63(t0, t1):
    town("alarm", tide=2.6, tide_flow_t=(t0, t1, 4.0), crack=0.8)
    bl = sphere("press", 34, (0, 4, 190), flesh("wall", "#c4505f", "#7a1a2e"), seg=32)
    bl.keyframe_insert("location", frame=F(t0))
    bl.location = (0, 4, 148)
    bl.keyframe_insert("location", frame=F(t1))
    cam = Cam()
    cam.key(t0, (0, -26, 3.5), (0, 6, 100), lens=18, focus=(0, 6, 100), fstop=10)
    cam.key(t1, (0, -20, 5.5), (0, 6, 130), lens=15, focus=(0, 6, 130), fstop=10, ease="EASE_IN_OUT")
    shk(cam, 0.8)
    sfx(t0, "growl", 1.0)
    sfx(t0 + 0.1, "rumble", 1.0)
    sfx(t0 + 1.2, "heartbeat", 1.0)


# ---- 64  "is choking,": the crack of light narrows, camera rushes up the neck
@S(64, 170, 171, "is choking: the crack of light pinches shut, camera rushes up")
def s64(t0, t1):
    o = town("alarm", tide=2.6, houses=False, cobble=False)
    o.crack.keyframe_insert("scale", frame=F(t0))
    o.crack.scale = (1.0, 0.08, 1.0)
    o.crack.keyframe_insert("scale", frame=F(t1))
    cam = Cam()
    cam.key(t0, (0, -6, 120), (0, 0, CRACK_Z), lens=24, focus=(0, 0, CRACK_Z), fstop=12)
    cam.key(t1, (0, -3, 188), (0, 0, CRACK_Z), lens=24, focus=(0, 0, CRACK_Z), fstop=12, ease="EASE_IN")
    shk(cam, 1.2)
    sfx(t0, "choke", 1.0)
    sfx(t0 + 0.4, "heartbeat", 1.0)
    sfx(t0, "whoosh", 0.8)


# ---- 65  "and my town is still": the town hangs on, wide, slow pull-back
@S(65, 171, 176, "and my town is still: everyone clinging, slow pull-back, flicker")
def s65(t0, t1):
    o = town("alarm", tide=(t0, 3.0, t1, 4.5), tide_flow_t=(t0, t1, 5.0), houses=True)
    pulse(o.shell, [t0 + 0.6, t0 + 1.7, t0 + 2.8, t0 + 3.5], 0.04, 0.4)
    src = folk_src("CL65", t0, t1, [0, 2, 4, 6], "cling", seed=3, spread=0.9)
    pts = []
    rnd = random.Random(2)
    for z in (4, 12, 21, 31, 42):
        for x in (-14, -6, 2, 9, 16):
            pts.append((x + rnd.uniform(-1, 1), wall_r(z) - 2.6, z))
    folk(src, len(pts), None, None, face=(0, 0), pts=pts, jit=8, scale=0.9)
    e = eli(t0, t1, "scared", loc=(-3, wall_r(8) - 2.2, 8.0), rot=180)
    e.pose(t0, armL=(172, 6), armR=(172, 6), legL=(40, 4), legR=(40, 4))
    l = leah(t0, t1, "scared", loc=(3, wall_r(8) - 2.2, 8.0), rot=180)
    l.pose(t0, armL=(172, 6), armR=(172, 6), legL=(40, 4), legR=(40, 4))
    cam = Cam()
    cam.key(t0, (0, 30, 14), (0, 55, 20), lens=24, focus=(0, 55, 20), fstop=8)
    cam.key(t1, (0, -6, 26), (0, 50, 22), lens=20, focus=(0, 50, 22), fstop=10, ease="EASE_IN_OUT")
    shk(cam, 0.7)
    sfx(t0, "rumble", 1.0)
    sfx(t0 + 0.6, "creak", 0.9)
    sfx(t0 + 1.7, "heartbeat", 0.9)


# ---- 66  "holding on.": final close-up, fade out in the edit
@S(66, 176, None, "holding on: Eli's face, determined, last push, fade to black")
def s66(t0, t1):
    town("alarm", tide=4.5, tide_flow_t=(t0, t1, 5.0), houses=False)
    e = eli(t0, t1, "determined", loc=(0, 12, 6.0), rot=0)
    e.pose(t0, armL=(172, 6), armR=(172, 6), legL=(40, 4), legR=(40, 4))
    tremble(e, 1.0)
    fp = (0, 12, 10.6)
    cam = Cam()
    cam.key(t0, (0.4, 6.0, 10.9), fp, lens=40, focus=fp, fstop=2.0)
    cam.key(t1, (0.2, 8.2, 10.7), fp, lens=52, focus=fp, fstop=2.0, ease="EASE_IN")
    shk(cam, 0.5)
    sfx(t0, "heartbeat", 1.0)
    sfx(t0 + 0.5, "rumble", 0.8)
