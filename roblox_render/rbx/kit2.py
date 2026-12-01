"""Shared helpers for the short stories (extracted from videos/stomach) + a data-driven shot director.
Used from videos/<slug>/shots.py:  from rbx.kit2 import *"""
import math, random, bmesh
from mathutils import Vector
from .core import *            # noqa: F401,F403
from .core import D, F, _MATS, _obj, _smooth
from . import chars, sets, acting, story          # noqa: F401
from .story import dangle, facing, lips, look_at, S, townie, mayor, grandma   # noqa: F401


def M(c, r=0.5, **kw):
    return mat("m" + c + str(r), hexc(c), r, **kw)


def emitm(c, s=3.0):
    return mat("e" + c + str(s), hexc(c), 0.4, emit=hexc(c), estr=s)


def up(p, z):
    return (p[0], p[1], p[2] + z)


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


def rope_line(name, p, q, r=0.14, col="#c8a36a"):
    p, q = Vector(p), Vector(q)
    d = q - p
    ob = cyl(name, r, d.length, tuple((p + q) / 2), M(col, 0.8), verts=8)
    ob.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
    return ob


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
            acting.shake(k, t0 + rnd.uniform(0, 0.3), n=5, amp=20, rate=6.0)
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


def tremble(ch, amp=1.0):
    noise(ch.hip, "rotation_euler", 1, 0.07 * amp, 2.2)
    noise(ch.hip, "rotation_euler", 0, 0.05 * amp, 2.6)
    noise(ch.neck, "rotation_euler", 2, 0.09 * amp, 2.0)
    noise(ch.hip, "location", 0, 0.08 * amp, 2.3)


# ================================================================== data-driven shot director
def mkcast(name, scale=1.0, **kw):
    """Character factory: f(t0, t1, expr, loc, rot) -> live Char."""
    def f(t0, t1, expr="neutral", loc=(0, 0, 0), rot=0.0):
        ch = chars.Char(name, loc=loc, rot=rot, scale=scale, **kw)
        return story._live(ch, t0, t1, expr)
    return f


def _do_action(ch, a, t0, t1):
    k = a[0]
    if k == "act":
        ch.act(t0 + (a[2] if len(a) > 2 else 0.0), a[1], expr=(a[3] if len(a) > 3 else None))
    elif k == "talk":
        lips(ch, t0, t1)
    elif k == "shout":
        lips(ch, t0, t1, "shout")
    elif k == "tremble":
        tremble(ch, a[1] if len(a) > 1 else 1.0)
    elif k == "walk":
        ch.walk(t0, t1, tuple(ch.root.location), a[1], rate=(a[2] if len(a) > 2 else 2.2))
    elif k == "run":
        ch.run(t0, t1, tuple(ch.root.location), a[1])
    elif k == "pose":
        ch.pose(t0 + a[1], **a[2])
    elif k == "face":
        ch.face(t0 + a[1], a[2])
    elif k == "look":
        look_at(ch, t0 + 0.05, a[1])
    elif k == "jump":
        ch.jump(t0 + a[1], a[2] if len(a) > 2 else 1.6, a[3] if len(a) > 3 else 0.5)
    elif k == "lookup":
        ch.pose(t0, head=(0, -28, 0))
    elif k == "cheer":
        ch.act(t0, "cheer", expr="joy")


def _fx(f, t0, t1):
    k = f[0]
    if k == "text":      # ("text", body, loc, dt, size, color)
        pop_text(f"tx{abs(hash(f[1])) % 9999}", f[1], f[2], t0 + f[3], f[4] if len(f) > 4 else 3.0,
                 f[5] if len(f) > 5 else "#ffe14a", dur=max(0.3, t1 - t0 - f[3] - 0.05))
    elif k == "sparkle":  # ("sparkle", loc, dt, scale, n)
        sparkle_on(f"sp{abs(hash(f[1])) % 9999}", f[1], t0 + f[2], f[3] if len(f) > 3 else 1.0, f[4] if len(f) > 4 else 10, seed=3)
    elif k == "steam":    # ("steam", loc, dt, n, scale)
        steam(f"st{abs(hash(f[1])) % 9999}", f[1], t0 + f[2], f[3] if len(f) > 3 else 6, 2, f[4] if len(f) > 4 else 1.0)
    elif k == "debris":   # ("debris", center, spread, dt, n, fall)
        debris(f"db{abs(hash(f[1])) % 9999}", f[1], f[2], t0 + f[3], 1.4, f[4] if len(f) > 4 else 20, 4, f[5] if len(f) > 5 else 20.0, 0.8)
    elif k == "bubbles":  # ("bubbles", area, z, n)
        bubbles("bb", f[1], f[2], t0, t1, f[3] if len(f) > 3 else 10, 2)
    elif k == "confetti":
        story.confetti("cf", f[1], f[2], t0 + f[3], 1.6, 60, seed=4, fall=12)


def build_camera(c, t0, t1):
    kind = c[0]
    cam = Cam()
    if kind == "push":      # ("push", tgt, d0, d1, yaw, pitch, lens, {yaw1,pitch1,lens1,fstop,roll})
        ex = c[7] if len(c) > 7 else {}
        cam.push(t0, t1, c[1], c[2], c[3], yaw=c[4], pitch=c[5], lens=c[6], yaw1=ex.get("yaw1"),
                 pitch1=ex.get("pitch1"), lens1=ex.get("lens1"), fstop=ex.get("fstop", 2.8), roll=ex.get("roll", 0.0))
    elif kind == "orbit":   # ("orbit", tgt, dist, yaw0, yaw1, pitch, lens, {pitch1,fstop})
        ex = c[7] if len(c) > 7 else {}
        cam.orbit(t0, t1, c[1], c[2], c[3], c[4], pitch=c[5], lens=c[6], fstop=ex.get("fstop", 3.0), pitch1=ex.get("pitch1"))
    elif kind == "move":    # ("move", p0, p1, a0, a1, lens, {lens1,fstop,roll,roll1})
        ex = c[6] if len(c) > 6 else {}
        fs = ex.get("fstop", 6.0)
        cam.key(t0, c[1], c[3], lens=c[5], focus=c[3], fstop=fs, roll=ex.get("roll", 0.0))
        cam.key(t1, c[2], c[4], lens=ex.get("lens1", c[5]), focus=c[4], fstop=fs, roll=ex.get("roll1", ex.get("roll", 0.0)),
                ease="EASE_IN_OUT")
    return cam


def direct(V, SPEC, set_fn, cast):
    """Register one shot per SPEC entry. Entry keys: w (start word), set{}, chars[], cam, crash, shake, hand,
    fx[], sfx[(dt,name,vol)], sfxw[(word,name,vol,offset)], lights[], hook(ctx), d (description)."""
    n = len(SPEC)
    for i, sp in enumerate(SPEC, 1):
        a = sp["w"]
        b = SPEC[i]["w"] if i < n else None

        def make(sp):
            def fn(t0, t1):
                o = set_fn(t0, t1, **sp.get("set", {}))
                chs = {}
                for c in sp.get("chars", []):
                    name, expr, loc, rot = c[0], c[1], c[2], c[3]
                    ch = cast[name](t0, t1, expr, loc, rot)
                    chs[name] = ch
                    for act in (c[4] if len(c) > 4 else []):
                        _do_action(ch, act, t0, t1)
                for f in sp.get("fx", []):
                    _fx(f, t0, t1)
                for l in sp.get("lights", []):
                    light("x" + str(abs(hash(str(l))) % 9999), l[0], l[1], l[2], l[3], l[4], target=l[5] if len(l) > 5 else None)
                ctx = dict(t0=t0, t1=t1, set=o, chars=chs)
                if sp.get("hook"):
                    sp["hook"](ctx)
                cam = build_camera(sp["cam"], t0, t1)
                if sp.get("crash"):
                    cr = sp["crash"]
                    cam.crash(t0 + cr[0], cr[1], cr[2], cr[3] if len(cr) > 3 else 0.15)
                if sp.get("shake"):
                    shk(cam, sp["shake"])
                else:
                    cam.handheld(sp.get("hand", 0.5))
                for dt, nm, vol in sp.get("sfx", []):
                    sfx(t0 + dt, nm, vol)
                for k, nm, vol, off in sp.get("sfxw", []):
                    sfx(story.w(k) + off, nm, vol)
            return fn
        S(i, a, b, sp.get("d", ""))(make(sp))
