"""chains / "Our houses hang upside down from the ceiling..." — Nika (11), a bottomless pit, a knock from below.
65 shots keyed to script word indices (audio/words.json), built with rbx.kit2.direct."""
from shotkit import *
from rbx import story
from rbx.story import *
from rbx.kit2 import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)

CZ = 46.0                       # ceiling height
NK = (0.0, -3.4, 0.3)           # Nika on the porch
DD = (-3.4, -3.0, 0.3)          # dad
EDGE = -5.0                     # front edge of the porch


# ================================================================== set
def house_src(name, wall, roof):
    src = D.collections.new(name)
    Mw, Mr, Mp = M(wall, 0.7), M(roof, 0.6), M("#4a3a2e", 0.8)
    box(name + "_plat", (11, 10, 0.6), (0, 0, -0.3), Mp, 0.05, coll=src)
    box(name + "_body", (8, 6.5, 5), (0, 1.6, 2.5), Mw, 0.15, coll=src)
    for sy, rx in ((-1, 30), (1, -30)):
        box(f"{name}_roof{sy}", (9.2, 4.6, 0.5), (0, 1.6 + sy * 1.9, 6.2), Mr, 0.1, rot=(rx, 0, 0), coll=src)
    box(name + "_door", (1.6, 0.2, 3.0), (0, -1.75, 1.5), M("#2a1a14", 0.7), 0.05, coll=src)
    for sx in (-1, 1):
        box(f"{name}_win{sx}", (1.4, 0.2, 1.3), (sx * 2.6, -1.75, 3.2), emitm("#ffb347", 5.0), 0.05, coll=src)
    for sx in (-1, 1):                                   # porch rail posts
        box(f"{name}_post{sx}", (0.25, 0.25, 1.6), (sx * 5.2, -4.8, 0.8), Mp, 0.03, coll=src)
    box(name + "_rail", (10.4, 0.2, 0.2), (0, -4.8, 1.5), Mp, 0.03, coll=src)
    return src


def chain_line(name, x, y, z0, z1):
    ob = cyl(name, 0.22, abs(z1 - z0), (x, y, (z0 + z1) / 2), M("#2a2d33", 0.4, metal=0.8), verts=8)
    return ob


def chain_city(t0, t1, ground=None, count=9, dim=1.0, lantern_glow=False, skip=()):
    world((0.05, 0.07, 0.13), 0.9)
    o = type("O", (), {})()
    ceil = plane("ceiling", 600, 600, (0, 0, CZ), flesh("ceil", "#3a3d46", "#15171c", scale=0.3, rough=0.8, bump=1.0, emit=0.03))
    srcs = [house_src("HA", "#b08a5a", "#6a3a2a"), house_src("HB", "#8aa0b0", "#3a4a5a"), house_src("HC", "#a0705a", "#4a3a3a")]
    spots = [(0, 0, 0), (-22, 6, 2.5), (24, 4, -2.0), (-44, 18, -3.0), (46, 16, 3.0), (-18, 34, 1.0), (14, 36, -1.5),
             (-58, 4, 1.0), (60, 2, -2.5), (0, 56, 2.0), (-36, 58, -2.0), (34, 60, 1.5)]
    o.houses = []
    for k, (x, y, dz) in enumerate(spots[:count]):
        if k in skip:
            continue
        h = instance(f"house{k}", srcs[k % 3], (x, y, dz), (1, 1, 1), None, (0, 0, (k % 3 - 1) * 6))
        chain_line(f"chain{k}", x, y + 1.6, dz + 6.4, CZ)
        o.houses.append(h)
    light("key", "AREA", (0, -34, 22), 120000 * dim, (1.0, 0.8, 0.58), 22, target=(0, 0, 2))
    light("rim", "AREA", (0, 40, 24), 70000 * dim, (0.5, 0.65, 1.0), 26, target=(0, 0, 2))
    light("ceilfill", "AREA", (0, 0, 40), 26000 * dim, (0.7, 0.8, 1.0), 60, rot=(0, 0, 0))
    light("under", "POINT", (0, -6, -8), 5000 if lantern_glow else 1500, (1.0, 0.7, 0.35), 3)
    if ground is not None:
        lower_world(ground)
    return o


def lower_world(gz):
    plane("lground", 420, 420, (0, 0, gz), M("#2f4a2a", 0.9))
    rnd = random.Random(3)
    cols = ["#e2725b", "#f2c14e", "#6fb3e0", "#9b8fd6", "#f0f0f0"]
    for i in range(16):
        x, y = rnd.uniform(-34, 34), rnd.uniform(-34, 34)
        h = rnd.uniform(1.8, 2.6)
        box(f"lh{i}", (2.6, 2.4, h), (x, y, gz + h / 2), M(cols[i % 5], 0.7), 0.06)
        box(f"lr{i}", (2.9, 2.7, 0.3), (x, y, gz + h + 0.15), M("#5a3a2a", 0.7), 0.05)
        box(f"lw{i}", (0.6, 0.1, 0.6), (x, y - 1.25, gz + h * 0.55), emitm("#ffcf70", 4.0), 0.02)
    light("lglow", "POINT", (0, 0, gz + 8), 26000, (1.0, 0.85, 0.55), 2.0)


def rope_drop(name, x, y, z_top, z_end, t0, t1, glow=True):
    """Rope from z_top down to a lantern that descends z_top -> z_end between t0 and t1."""
    rp = cyl(name + "_r", 0.07, 1.0, (x, y, z_top - 0.5), M("#c8a36a", 0.8), verts=6)
    ln = empty(name + "_lan", (x, y, z_top - 1.0))
    sphere(name + "_core", 0.45, (0, 0, 0), emitm("#ffd890", 14.0), parent=ln, seg=12)
    box(name + "_cage", (0.9, 0.9, 1.1), (0, 0, 0), M("#2a2a2a", 0.4, metal=0.8), 0.04, parent=ln)
    lt = light(name + "_light", "POINT", (0, 0, 0), 9000 if glow else 100, (1.0, 0.8, 0.5), 0.5)
    lt.parent = ln
    for tt, z in ((t0, z_top - 1.0), (t1, z_end)):
        ln.location = (x, y, z)
        ln.keyframe_insert("location", frame=F(tt))
        L = max(0.2, z_top - z)
        rp.scale = (1, 1, L)
        rp.location = (x, y, z_top - L / 2)
        rp.keyframe_insert("scale", frame=F(tt))
        rp.keyframe_insert("location", frame=F(tt))
    return ln


def shadow_figs(t0, t1, gz, up_to, n=14, seed=1):
    """Long black shadow strips stretching up from the lower world toward the camera."""
    rnd = random.Random(seed)
    Mb = mat("shadowblk", (0.0, 0.0, 0.0), 0.9, emit=(0.02, 0.0, 0.03), estr=0.1)
    for i in range(n):
        x, y = rnd.uniform(-16, 16), rnd.uniform(-8, 12)
        s = box(f"sh{i}", (0.9, 0.35, 1.0), (x, y, gz), Mb, 0.0)
        ts = t0 + rnd.uniform(0, 0.6)
        s.scale = (1, 1, 0.1)
        s.keyframe_insert("scale", frame=F(ts))
        s.keyframe_insert("location", frame=F(ts))
        L = up_to - gz
        s.scale = (1, 1, L)
        s.location = (x * 0.4, y * 0.4, gz + L / 2)
        s.keyframe_insert("scale", frame=F(t1))
        s.keyframe_insert("location", frame=F(t1))


# ================================================================== cast
cast = dict(
    nika=mkcast("Nika", skin="#f1dfc6", shirt="#3fa7a0", pants="#3a3a4a", hair="bob", hair_color="#4a2e1c", face="girl",
                sleeves="long", scale=0.95),
    dad=mkcast("Dad", skin="#e9c7a6", shirt="#7a7f8a", pants="#3b3f4a", hair="short", hair_color="#3a2a1e", face="mustache",
               sleeves="long", scale=1.15, extras=("beard:#4a3a2a",)),
    mom=mkcast("Mom", skin="#f1dfc6", shirt="#d86a7a", pants="#3a3a4a", hair="bob", hair_color="#7a3a1e", face="girl",
               sleeves="long", scale=1.1),
    tinymom=mkcast("TinyMom", skin="#f1dfc6", shirt="#d86a7a", pants="#3a3a4a", hair="bob", hair_color="#7a3a1e", face="girl",
                   sleeves="long", scale=0.32),
)


# ================================================================== special shot hooks
def h_shoe(ctx):
    t0, t1 = ctx["t0"], ctx["t1"]
    sh = box("shoe", (0.7, 1.5, 0.7), (0.4, -5.6, 1.0), M("#f4f4f4", 0.5), 0.15)
    sh.keyframe_insert("location", frame=F(t0 + 0.15))
    sh.keyframe_insert("rotation_euler", frame=F(t0 + 0.15))
    sh.location = (0.4, -5.6, -120.0)
    sh.rotation_euler = (math.radians(900), math.radians(200), 0)
    sh.keyframe_insert("location", frame=F(t1))
    sh.keyframe_insert("rotation_euler", frame=F(t1))


def h_drop_house(ctx):
    """Mom's house breaks off and falls."""
    t0, t1 = ctx["t0"], ctx["t1"]
    hs = D.collections.get("HC") or house_src("HC", "#a0705a", "#4a3a3a")
    h = instance("momhouse", hs, (-22, 6, 2.5), (1, 1, 1), None, (0, 0, 0))
    h.keyframe_insert("location", frame=F(t0 + 0.3))
    h.keyframe_insert("rotation_euler", frame=F(t0 + 0.3))
    h.location = (-22, 6, -150)
    h.rotation_euler = (math.radians(35), math.radians(10), math.radians(25))
    h.keyframe_insert("location", frame=F(t1))
    h.keyframe_insert("rotation_euler", frame=F(t1))


def h_lantern_lower(zend, z_from_t=0.0):
    def f(ctx):
        rope_drop("lan", 1.0, EDGE - 0.6, 0.6, zend, ctx["t0"] + z_from_t, ctx["t1"])
    return f


def h_sign(ctx):
    root = empty("sign", (0, 1.0, -88.0))
    box("sgn_b", (5.2, 0.25, 3.0), (0, 0, 0), M("#e8d9b0", 0.8), 0.05, parent=root)
    text("sgn_t1", "JUMP!", (0, -0.2, 0.55), 0.8, M("#8a1a1a", 0.6), parent=root)
    text("sgn_t2", "IT'S SAFE!", (0, -0.2, -0.55), 0.6, M("#8a1a1a", 0.6), parent=root)
    root.rotation_euler = (0, 0, 0)


def h_shadow(gz, up_to):
    def f(ctx):
        shadow_figs(ctx["t0"], ctx["t1"], gz, up_to, 16, seed=int(ctx["t0"] * 10))
    return f


def h_rope_move(ctx):
    t0, t1 = ctx["t0"], ctx["t1"]
    rp = cyl("rope_end", 0.09, 40.0, (1.0, EDGE - 0.6, -19.0), M("#c8a36a", 0.8), verts=6)
    noise(rp, "location", 0, 0.25, 3.0)
    noise(rp, "rotation_euler", 1, 0.06, 2.5)
    # Mom's shadow climbing the rope
    Mb = mat("shadowblk", (0.0, 0.0, 0.0), 0.9, emit=(0.02, 0.0, 0.03), estr=0.1)
    ms = box("momshadow", (1.6, 0.4, 4.0), (1.0, EDGE - 0.5, -40.0), Mb, 0.1)
    ms.keyframe_insert("location", frame=F(t0))
    ms.location = (1.0, EDGE - 0.5, -3.0)
    ms.keyframe_insert("location", frame=F(t1))


# ================================================================== the shots (word index, set, chars, cam, ...)
SPEC = [
    # 1  HOOK: crane down from the chains to Nika, the pit open below
    dict(w=0, d="HOOK: crane down the chains onto Nika at the porch edge",
         set=dict(), chars=[("nika", "gasp", NK, 0, [("lookup",)])],
         cam=("move", (6, -14, 44), (2, -17, 5), (0, 6, 24), (0, -3.4, 4.6), 22, dict(fstop=7.0)),
         crash=(0.35, 22, 16, 0.3), shake=0.5, sfx=[(0, "rumble", 0.8), (0.05, "whoosh", 0.9), (0.5, "creak", 0.7)]),
    # 2  upside down from the ceiling
    dict(w=3, d="upside down from the ceiling: look up the forest of chains",
         set=dict(), chars=[("nika", "lookup", NK, 0, [("lookup",)])],
         cam=("move", (4, -12, 3), (-6, -22, 8), (4, 6, 30), (0, 20, 44), 20, dict(fstop=9.0, roll1=5)),
         sfx=[(0, "creak", 0.8), (0.9, "wind", 0.5)]),
    # 3  and below us is
    dict(w=8, d="and below us is: camera slides to the edge and tips down",
         set=dict(), chars=[("nika", "worried", NK, 0, [("look", (0, -9, -20))])],
         cam=("move", (6, -12, 5), (1, -8.5, 7), (0, -4.5, 2), (0, -5, -30), 24, dict(fstop=8.0)),
         sfx=[(0, "whoosh", 0.6), (0.6, "wind", 0.7)]),
    # 4  nothing,
    dict(w=12, d="nothing: straight down into the black, a slow plunge",
         set=dict(), chars=[],
         cam=("move", (0, -5.6, 3), (0, -5.6, -30), (0, -5.6, -20), (0, -5.6, -80), 24, dict(fstop=12.0)),
         sfx=[(0, "wind", 0.8), (0.3, "rise", 0.4)]),
    # 5  no ground,
    dict(w=13, d="no ground: Nika kneels and stares over the edge",
         set=dict(), chars=[("nika", "worried", (0, -4.0, 0.3), 0, [("pose", 0, dict(torso=(0, 22, 0), head=(0, 22, 0), armL=(70, 14), armR=(70, 14), hipz=-0.6, legL=(60, 4), legR=(60, 4)))])],
         cam=("push", (0, -4.0, 2.4), 8.0, 4.6, 160, 20, 30, dict(yaw1=185)), sfx=[(0.1, "gasp", 0.4), (0.6, "wind", 0.6)]),
    # 6  just a pit so deep
    dict(w=15, d="just a pit so deep: camera plunges down along the chain",
         set=dict(), chars=[],
         cam=("move", (0, -7, 6), (0, -7, -70), (0, -2, 0), (0, -2, -90), 22, dict(fstop=12.0, roll1=-6)),
         shake=0.4, sfx=[(0, "whoosh", 0.8), (0.2, "wind", 0.8), (0.8, "rise", 0.5)]),
    # 7  that a dropped shoe
    dict(w=20, d="that a dropped shoe: the shoe tumbles away, camera follows",
         set=dict(), chars=[("nika", "shock", NK, 0, [("act", "reach", 0.0)])], hook=h_shoe,
         cam=("move", (2.5, -9, 3), (2.5, -9, -60), (0.4, -5.6, 0.5), (0.4, -5.6, -70), 26, dict(fstop=9.0)),
         sfx=[(0.1, "whoosh", 0.7), (0.15, "gasp", 0.4)]),
    # 8  never lands.
    dict(w=24, d="never lands: the shoe is a speck in the black; pull up to Nika's face",
         set=dict(), chars=[("nika", "worried", NK, 0, [("look", (0, -5, -40))])], hook=h_shoe,
         cam=("move", (0, -5.8, -30), (0.5, -10.5, 4.6), (0.4, -5.6, -90), (0, -3.4, 4.6), 30, dict(fstop=6.0)),
         sfx=[(0.2, "wind", 0.8), (1.0, "heartbeat", 0.8)]),
    # 9  Every house hangs
    dict(w=26, d="Every house hangs: wide on the hanging houses, tilt up the chains",
         set=dict(), chars=[],
         cam=("move", (-18, -34, 3), (12, -36, 16), (-10, 8, 14), (0, 10, 36), 22, dict(fstop=9.0)),
         sfx=[(0.1, "creak", 0.8), (0.5, "chain", 0.6)]),
    # 10  by one chain.
    dict(w=29, d="by one chain: push in on a single iron chain link, creaking",
         set=dict(), chars=[],
         cam=("move", (4, -12, 22), (0.6, -6, 26), (0, 1.6, 20), (0, 1.6, 26), 34, dict(fstop=2.6)),
         sfx=[(0, "creak", 1.0), (0.9, "chain", 0.9)]),
    # 11  Mom always said,
    dict(w=32, d="Mom always said: Mom bends down to Nika, warm light",
         set=dict(), chars=[("mom", "worried", (2.6, -3.3, 0.3), -60, [("talk",), ("act", "point", 0.2, "worried")]),
                            ("nika", "worried", (-1.0, -3.4, 0.3), 45, [])],
         lights=[("POINT", (1, -9, 5), 4000, (1.0, 0.8, 0.55), 0.8, (1, -3.4, 4))],
         cam=("push", (1.0, -3.4, 4.2), 9.0, 5.6, -20, 4, 30, dict(yaw1=10)), sfx=[(0.2, "whisper", 0.5)]),
    # 12  if you hear a chain
    dict(w=35, d="if you hear a chain: Mom's finger up, the chain trembles",
         set=dict(), chars=[("mom", "scared", (2.2, -3.3, 0.3), -50, [("talk",), ("act", "point", 0.0)])],
         cam=("move", (1.5, -9, 5), (2.6, -6.5, 5.2), (2.2, -3.3, 4.6), (2.2, -3.3, 4.8), 40, dict(fstop=2.2)),
         crash=(0.4, 40, 30, 0.2), sfx=[(0.1, "creak", 0.8), (0.5, "chain", 0.7)]),
    # 13  snap,
    dict(w=40, d="snap: a chain SNAPS far away, a house falls, shake",
         set=dict(skip=(1,)), chars=[("nika", "terror", NK, 0, [("act", "recoil", 0.0)])], hook=h_drop_house,
         cam=("move", (4, -13, 4), (8, -15, 6), (0, -3.4, 4.4), (-20, 6, 2), 26, dict(fstop=6.0)),
         crash=(0.1, 26, 16, 0.12), shake=1.2, sfx=[(0.05, "crash", 1.0), (0.1, "chain", 1.0), (0.2, "gasp", 0.6)]),
    # 14  don't look.
    dict(w=41, d="don't look: Mom's hand over Nika's eyes, Nika squeezes shut",
         set=dict(), chars=[("mom", "worried", (2.0, -3.3, 0.3), -50, [("talk",)]),
                            ("nika", "yawn", (-0.6, -3.4, 0.3), 30, [("act", "hands_face", 0.2)])],
         cam=("push", (0.8, -3.4, 4.2), 8.0, 5.0, -15, 4, 32, dict(yaw1=15)), sfx=[(0.3, "whisper", 0.6), (0.8, "heartbeat", 0.7)]),
    # 15  I'm Nika,
    dict(w=43, d="I'm Nika: hero orbit, lamp-lit",
         set=dict(), chars=[("nika", "smile", NK, 0, [("act", "wave", 0.0), ("talk",)])],
         cam=("orbit", (0, -3.4, 4.0), 8.0, -28, 20, -6, 28), sfx=[(0, "whoosh", 0.5), (0.3, "sparkle", 0.4)]),
    # 16  I'm 11,
    dict(w=45, d="I'm 11: arms up, 11 pops",
         set=dict(), chars=[("nika", "happy", NK, 0, [("act", "cheer", 0.0), ("talk",)])],
         fx=[("text", "11", (2.6, -5.2, 7.6), 0.55, 3.2, "#ffe14a"), ("sparkle", (2.6, -5.3, 8), 0.55, 1.2, 10)],
         cam=("push", (0, -3.4, 4.8), 10.0, 6.6, 8, -4, 28, dict(yaw1=-10)), crash=(0.5, 28, 20, 0.14),
         sfx=[(0.55, "pop", 0.8), (0.55, "ding", 0.6)]),
    # 17  and last spring,
    dict(w=47, d="last spring: slide past the neighbouring houses, a flower box",
         set=dict(), chars=[],
         cam=("move", (-8, -20, 4), (8, -20, 6), (-18, 6, 4), (-6, 6, 4), 26, dict(fstop=6.0)),
         sfx=[(0, "wind", 0.5), (0.6, "creak", 0.5)]),
    # 18  mom's room fell.
    dict(w=50, d="mom's room fell: the neighbour house snaps and plunges, camera follows down",
         set=dict(skip=(1,)), chars=[], hook=h_drop_house,
         cam=("move", (-8, -26, 8), (-12, -30, -30), (-22, 6, 4), (-22, 6, -60), 24, dict(fstop=9.0)),
         shake=1.0, sfx=[(0.1, "chain", 1.0), (0.2, "crash", 1.0), (0.6, "whoosh", 0.9), (1.0, "boom", 0.5)]),
    # 19  That's what dad told me.
    dict(w=53, d="That's what dad told me: Dad speaks to Nika, two-shot",
         set=dict(), chars=[("dad", "worried", DD, 25, [("talk",), ("act", "shrug", 0.5)]),
                            ("nika", "worried", (1.6, -3.4, 0.3), -30, [])],
         cam=("move", (4, -13, 5), (1, -10, 5.2), (-1.0, -3.2, 4.2), (-0.8, -3.2, 4.6), 32, dict(fstop=3.0)),
         sfx=[(0.1, "wind", 0.5)]),
    # 20  It dropped in the night,
    dict(w=58, d="It dropped in the night: a lit window falls into the dark",
         set=dict(dim=0.5), chars=[],
         hook=lambda c: [rope_drop("fl", -22, 6, 6.0, -140.0, c["t0"], c["t1"], glow=False)],
         cam=("move", (-12, -22, -6), (-16, -24, -60), (-22, 6, 0), (-22, 6, -80), 24, dict(fstop=9.0)),
         sfx=[(0, "wind", 0.8), (0.4, "creak", 0.6), (0.9, "heartbeat", 0.7)]),
    # 21  with her inside.
    dict(w=63, d="with her inside: Nika's face, tears, slow push",
         set=dict(dim=0.6), chars=[("nika", "cry", NK, 0, [("act", "hands_face", 0.2)])],
         cam=("push", (0, -3.4, 4.8), 9.0, 4.6, -10, 2, 40, dict(fstop=2.0)), sfx=[(0.2, "gasp", 0.6), (0.8, "heartbeat", 0.9)]),
    # 22  Since then,
    dict(w=66, d="Since then: Nika sits on the porch edge alone, orbit",
         set=dict(dim=0.7), chars=[("nika", "sleepy", (0, -4.2, 0.3 + 2.0 - 1.95), 0,
                                    [("pose", 0, dict(legL=(85, 3), legR=(85, -3), armL=(30, 6), armR=(30, 6), head=(0, 14, 0)))])],
         cam=("orbit", (0, -4.2, 2.4), 9.0, 30, -35, -4, 28), sfx=[(0, "wind", 0.6)]),
    # 23  I hear knocking
    dict(w=68, d="I hear knocking: low angle, ear to the planks",
         set=dict(dim=0.7), chars=[("nika", "worried", (0, -3.0, 0.3), 0,
                                    [("pose", 0, dict(torso=(0, 70, 0), head=(0, 10, 0), hipz=-1.2, armL=(70, 10), armR=(70, 10), legL=(70, 3), legR=(70, 3)))])],
         cam=("move", (4, -9, 0.6), (2.0, -6.4, 0.8), (0, -3.0, 1.2), (0, -3.0, 1.2), 30, dict(fstop=2.4)),
         sfx=[(0.1, "heartbeat", 0.8)]),
    # 24  from below.
    dict(w=71, d="from below: camera hangs over the edge looking down at the black",
         set=dict(dim=0.7), chars=[],
         cam=("move", (0, -4.8, 2.0), (0, -4.8, -4), (0, -5.5, -30), (0, -5.5, -60), 22, dict(fstop=12.0)),
         sfx=[(0, "wind", 0.6), (0.7, "knock", 0.5)]),
    # 25  Three knocks.
    dict(w=73, d="Three knocks: each knock is a camera jolt and dust",
         set=dict(dim=0.7), chars=[("nika", "scared", NK, 0, [("act", "recoil", 0.0)])],
         fx=[("debris", (0, -4, 4), (6, 4, 2), 0.1, 10, 10)],
         cam=("move", (5, -10, 4), (3, -9, 4.4), (0, -3.4, 3.4), (0, -3.4, 4.4), 28, dict(fstop=3.5)),
         shake=0.5, sfx=[(0.0, "knock", 1.0), (0.4, "knock", 1.0), (0.8, "knock", 1.0)]),
    # 26  Pause.
    dict(w=75, d="Pause: silence, Nika frozen, extremely slow push",
         set=dict(dim=0.6), chars=[("nika", "worried", NK, 0, [("tremble", 0.4)])],
         cam=("push", (0, -3.4, 4.6), 9.0, 6.5, 0, 3, 34, dict(fstop=2.4)), hand=0.2, sfx=[(0.3, "heartbeat", 0.9)]),
    # 27  Three knocks.
    dict(w=76, d="Three knocks again, louder: the platform shakes",
         set=dict(dim=0.6), chars=[("nika", "terror", NK, 0, [("act", "brace", 0.0), ("tremble", 1.0)])],
         fx=[("debris", (0, -4, 6), (8, 5, 2), 0.1, 14, 14)],
         cam=("move", (-5, -9, 3), (-3, -8, 3.6), (0, -3.4, 3.8), (0, -3.4, 4.6), 26, dict(fstop=3.5)),
         shake=1.0, sfx=[(0.0, "knock", 1.0), (0.5, "knock", 1.0), (1.0, "knock", 1.0), (1.3, "creak", 0.8)]),
    # 28  Tonight, I lowered a
    dict(w=78, d="Tonight: Nika at the edge with a lantern, determined",
         set=dict(lantern_glow=True), chars=[("nika", "determined", (0.4, -4.0, 0.3), 0, [("act", "reach", 0.0)])],
         lights=[("POINT", (1, -6.5, 4), 2500, (1.0, 0.8, 0.5), 0.5, (0.4, -4, 4))],
         cam=("push", (0.4, -4.0, 4.0), 9.0, 5.8, -22, 4, 30, dict(yaw1=8)), sfx=[(0.2, "click", 0.6), (0.5, "sparkle", 0.4)]),
    # 29  lantern on a rope.
    dict(w=82, d="lantern on a rope: it swings out and starts to descend, camera follows",
         set=dict(lantern_glow=True), chars=[], hook=h_lantern_lower(-60.0),
         cam=("move", (3, -10, 3), (3, -10, -40), (1.0, -5.6, 0), (1.0, -5.6, -48), 26, dict(fstop=7.0)),
         sfx=[(0.0, "rope", 0.9), (0.4, "whoosh", 0.5)]),
    # 30  The rope kept going.
    dict(w=86, d="The rope kept going: the lantern is a tiny star far below, rope unspools",
         set=dict(lantern_glow=True), chars=[], hook=h_lantern_lower(-190.0),
         cam=("move", (4, -9, -10), (4, -9, -130), (1.0, -5.6, -40), (1.0, -5.6, -160), 22, dict(fstop=12.0)),
         sfx=[(0.0, "rope", 0.9), (0.8, "rope", 0.7), (1.2, "wind", 0.7)]),
    # 31  Then,
    dict(w=90, d="Then: Nika watches, eyes reflecting the lantern",
         set=dict(lantern_glow=True), chars=[("nika", "lookdown", (0.4, -4.4, 0.3), 0, [("pose", 0, dict(head=(0, 24, 0)))])],
         cam=("push", (0.4, -4.4, 4.7), 8.0, 4.5, 14, 6, 42, dict(fstop=2.0)), sfx=[(0.1, "heartbeat", 0.8)]),
    # 32  the light touched
    dict(w=91, d="the light touched: the lantern nears something, a faint glow below",
         set=dict(lantern_glow=True, ground=-96.0), chars=[], hook=h_lantern_lower(-92.0),
         cam=("move", (2, -8, -50), (2, -8, -78), (1.0, -5.6, -80), (1.0, -5.6, -92), 26, dict(fstop=8.0)),
         sfx=[(0.1, "rise", 0.6)]),
    # 33  ground.
    dict(w=94, d="ground: the lantern touches grass, a lit circle blooms",
         set=dict(ground=-96.0), chars=[], hook=h_lantern_lower(-95.0),
         cam=("move", (2, -12, -60), (2, -14, -84), (1.0, -5.6, -94), (1.0, -5.6, -95), 24, dict(fstop=8.0)),
         crash=(0.1, 24, 16, 0.4), sfx=[(0.0, "ding", 1.0), (0.3, "sparkle", 0.9), (0.4, "rise", 0.6)]),
    # 34  Tiny houses
    dict(w=95, d="Tiny houses: tiny town glowing far below, high aerial",
         set=dict(ground=-96.0), chars=[],
         cam=("move", (6, -14, -20), (4, -10, -50), (0, 0, -96), (0, 0, -96), 24, dict(fstop=10.0)),
         sfx=[(0.1, "sparkle", 0.6)]),
    # 35  stood upright,
    dict(w=97, d="stood upright: sweep over the tiny upright houses",
         set=dict(ground=-96.0), chars=[],
         cam=("move", (-14, -12, -70), (14, -12, -72), (-6, 0, -96), (6, 0, -96), 30, dict(fstop=6.0)),
         sfx=[(0.1, "place", 0.5)]),
    # 36  windows glowing.
    dict(w=99, d="windows glowing: closer, the little windows warm",
         set=dict(ground=-96.0), chars=[],
         cam=("move", (-6, -14, -88), (6, -10, -90), (0, 0, -95), (2, 0, -95), 34, dict(fstop=4.0)),
         sfx=[(0.2, "sparkle", 0.5)]),
    # 37  People waved
    dict(w=101, d="People waved: tiny figures wave up",
         set=dict(ground=-96.0), chars=[("tinymom", "happy", (0, 0, -96.0), 0, [("act", "wave", 0.0)])],
         cam=("push", (0, 0, -94.5), 9.0, 5.0, 0, 18, 28, dict(fstop=3.0)), sfx=[(0.2, "crowd", 0.5)]),
    # 38  up at me.
    dict(w=103, d="up at me: from the lower world, looking up at the small light and the chains",
         set=dict(ground=-96.0), chars=[],
         cam=("move", (0, -6, -94), (0, -6, -90), (0, 0, -40), (0, 0, 20), 18, dict(fstop=10.0)),
         sfx=[(0.1, "rise", 0.6)]),
    # 39  A woman held
    dict(w=106, d="A woman held: a woman steps forward in the light",
         set=dict(ground=-96.0), chars=[("tinymom", "worried", (0, 0, -96.0), 0, [("act", "reach", 0.0)])], hook=h_sign,
         cam=("push", (0, 0, -94.5), 9.0, 6.0, 12, 10, 30, dict(fstop=3.0)), sfx=[(0.2, "whoosh", 0.4)]),
    # 40  a sign.
    dict(w=109, d="a sign: the sign rises into frame",
         set=dict(ground=-96.0), chars=[], hook=h_sign,
         cam=("move", (0, -10, -90), (0, -7.5, -88), (0, 1, -88), (0, 1, -88), 30, dict(fstop=3.0)), sfx=[(0.2, "place", 0.6)]),
    # 41  Jump!
    dict(w=111, d="Jump!: the word JUMP pops huge, crash zoom",
         set=dict(ground=-96.0), chars=[], hook=h_sign,
         fx=[("text", "JUMP!", (0, -2.0, -88), 0.0, 3.0, "#ff5a3a")],
         cam=("push", (0, 1, -88), 9.0, 5.5, 0, 0, 32), crash=(0.05, 32, 24, 0.15), shake=0.6,
         sfx=[(0.0, "boom", 0.8), (0.05, "pop", 0.8)]),
    # 42  It's safe!
    dict(w=112, d="It's safe!: sign close-up, handwriting",
         set=dict(ground=-96.0), chars=[], hook=h_sign,
         cam=("push", (0, 1, -88.4), 6.0, 3.6, 8, 0, 36, dict(yaw1=-8)), sfx=[(0.2, "sparkle", 0.6)]),
    # 43  Mom's handwriting.
    dict(w=114, d="Mom's handwriting: Nika's face, tears of recognition",
         set=dict(lantern_glow=True), chars=[("nika", "cry", (0.4, -4.4, 0.3), 0, [("act", "hands_face", 0.3)])],
         cam=("push", (0.4, -4.4, 4.7), 8.0, 4.4, 12, 3, 44, dict(fstop=2.0)), sfx=[(0.3, "heartbeat", 0.8), (0.9, "sniff", 0.6)]),
    # 44  Then,
    dict(w=116, d="Then: a dark shape enters frame behind Nika",
         set=dict(lantern_glow=True), chars=[("nika", "happy", NK, 0, [("lookup",)]),
                                             ("dad", "neutral", (-8.4, -3.0, 0.3), 90, [("walk", (-3.6, -3.0, 0.3), 1.8)])],
         cam=("move", (6, -11, 4), (3, -9, 4.4), (0, -3.4, 4.4), (-1.5, -3.2, 4.6), 28, dict(fstop=3.5)), sfx=[(0.1, "footsteps", 0.7)]),
    # 45  dad's hand closed
    dict(w=117, d="dad's hand closed: close on Dad's hand grabbing the shoulder",
         set=dict(lantern_glow=True), chars=[("dad", "worried", (-2.6, -3.0, 0.3), 40, [("pose", 0, dict(armR=(95, -8)))]),
                                             ("nika", "shock", (0.0, -3.4, 0.3), 0, [])],
         cam=("move", (2, -8.5, 4.6), (1.0, -6.5, 4.4), (-0.6, -3.3, 3.6), (-0.6, -3.3, 3.6), 40, dict(fstop=2.2)),
         crash=(0.2, 40, 30, 0.14), sfx=[(0.25, "thud", 0.8), (0.3, "gasp", 0.6)]),
    # 46  on my shoulder.
    dict(w=121, d="on my shoulder: Nika frozen, looking back over her shoulder",
         set=dict(lantern_glow=True), chars=[("dad", "worried", (-2.6, -3.0, 0.3), 40, [("pose", 0, dict(armR=(95, -8)))]),
                                             ("nika", "scared", (0.0, -3.4, 0.3), 0, [("pose", 0, dict(head=(40, 0, 0)))])],
         cam=("push", (-0.6, -3.3, 4.4), 8.5, 5.5, -20, 6, 34, dict(yaw1=10)), sfx=[(0.2, "heartbeat", 0.8)]),
    # 47  Don't.
    dict(w=123, d="Don't: Dad's stern face close-up",
         set=dict(lantern_glow=True), chars=[("dad", "worried", (0, -3.4, 0.3), 0, [("talk",)])],
         cam=("push", (0, -3.4, 5.6), 9.0, 5.0, -8, 0, 42, dict(fstop=2.0)), crash=(0.1, 42, 54, 0.3), sfx=[(0.1, "whisper", 0.5)]),
    # 48  She's alive,
    dict(w=124, d="She's alive: Nika turns on him, shouting through tears",
         set=dict(lantern_glow=True), chars=[("nika", "scream", NK, 0, [("shout",), ("act", "fists", 0.0)])],
         cam=("push", (0, -3.4, 4.8), 8.0, 4.8, 18, 2, 36, dict(yaw1=-10)), shake=0.6, sfx=[(0.1, "scream_kid", 0.5)]),
    # 49  dad!
    dict(w=126, d="dad!: crash zoom on Nika's wet eyes",
         set=dict(lantern_glow=True), chars=[("nika", "cry", NK, 0, [("shout",)])],
         cam=("push", (0, -3.4, 5.0), 7.0, 4.4, 0, 0, 40, dict(fstop=1.8)), crash=(0.05, 40, 60, 0.4), sfx=[(0.1, "boom", 0.6)]),
    # 50  I know.
    dict(w=127, d="I know: Dad lowers his head, quiet",
         set=dict(lantern_glow=True), chars=[("dad", "worried", (0, -3.4, 0.3), 0, [("pose", 0, dict(head=(0, 22, 0)))])],
         cam=("push", (0, -3.4, 5.0), 8.0, 5.8, 14, -4, 38, dict(pitch1=4)), hand=0.3, sfx=[(0.2, "wind", 0.5)]),
    # 51  His voice cracked.
    dict(w=129, d="His voice cracked: Dad's eyes glisten, macro",
         set=dict(lantern_glow=True), chars=[("dad", "cry", (0, -3.4, 0.3), 0, [("talk",)])],
         cam=("push", (0, -3.6, 5.2), 6.0, 3.6, -6, 0, 50, dict(fstop=1.8)), hand=0.3, sfx=[(0.3, "sniff", 0.7)]),
    # 52  She's been calling me ... for a year.
    dict(w=132, d="She's been calling me for a year: Dad confesses, orbit",
         set=dict(lantern_glow=True), chars=[("dad", "worried", (0, -3.4, 0.3), 0, [("talk",)]),
                                             ("nika", "worried", (3.2, -3.0, 0.3), -40, [])],
         cam=("orbit", (0, -3.4, 4.6), 8.0, -30, 26, 0, 30), sfx=[(0.3, "whisper", 0.5)]),
    # 53  I almost went.
    dict(w=139, d="I almost went: Dad stares down into the pit, regret",
         set=dict(lantern_glow=True), chars=[("dad", "lookdown", (0, -4.2, 0.3), 0, [("pose", 0, dict(head=(0, 26, 0)))])],
         cam=("move", (4, -11, 6), (2, -8, 5.4), (0, -4.2, 3), (0, -4.2, 4.4), 28, dict(fstop=3.0)), sfx=[(0.3, "wind", 0.7)]),
    # 54  Then, why didn't you?
    dict(w=142, d="why didn't you: Nika questions Dad, tight over the shoulder",
         set=dict(lantern_glow=True), chars=[("nika", "worried", (1.0, -3.4, 0.3), -25, [("talk",)]),
                                             ("dad", "worried", (-2.8, -3.0, 0.3), 30, [])],
         cam=("move", (4.5, -10.5, 5.0), (3, -9, 5.0), (-1.2, -3.2, 4.6), (-1.2, -3.2, 4.6), 36, dict(fstop=2.4)),
         sfx=[(0.3, "heartbeat", 0.8)]),
    # 55  Look at their shadows.
    dict(w=146, d="Look at their shadows: Dad points down at the tiny town",
         set=dict(lantern_glow=True, ground=-96.0), chars=[("dad", "worried", (0, -4.2, 0.3), 0, [("act", "point", 0.0)])],
         cam=("move", (4, -11, 5), (1, -8, 4), (0, -4.2, 4), (0, -5, -40), 26, dict(fstop=6.0)), sfx=[(0.3, "whoosh", 0.5), (0.8, "wind", 0.6)]),
    # 56  I raised the lantern.
    dict(w=150, d="I raised the lantern: Nika hauls the lantern up, light sweeping",
         set=dict(lantern_glow=True), chars=[("nika", "determined", NK, 0, [("act", "cheer", 0.0)])],
         lights=[("POINT", (0, -6, 9), 6000, (1.0, 0.8, 0.5), 0.5, (0, -3.4, 5))],
         cam=("move", (3, -9, 2.0), (3, -9, 6.5), (0, -3.4, 3.0), (0, -3.4, 6.5), 26, dict(fstop=3.0)), sfx=[(0.1, "rope", 0.8), (0.9, "rise", 0.6)]),
    # 57  Down there,
    dict(w=154, d="Down there: pit view, the lit town far below, whip down",
         set=dict(ground=-96.0), chars=[],
         cam=("move", (0, -6, -4), (0, -3, -40), (0, 0, -96), (0, 0, -96), 20, dict(fstop=10.0)), sfx=[(0, "whoosh", 0.7)]),
    # 58  every shadow stretched
    dict(w=156, d="every shadow stretched: black shadows begin stretching toward us",
         set=dict(ground=-96.0), chars=[], hook=h_shadow(-96.0, -40.0),
         cam=("move", (0, -12, -70), (0, -10, -60), (0, 0, -96), (0, 0, -80), 24, dict(fstop=8.0)),
         sfx=[(0.1, "rumble", 0.8), (0.4, "whisper", 0.6)]),
    # 59  toward us.
    dict(w=159, d="toward us: shadows reach up, camera tilts up with them",
         set=dict(ground=-96.0), chars=[], hook=h_shadow(-96.0, -20.0),
         cam=("move", (0, -8, -80), (0, -8, -50), (0, 0, -90), (0, 0, -30), 22, dict(fstop=10.0)),
         sfx=[(0.1, "growl", 0.7), (0.6, "rise", 0.7)]),
    # 60  Up the walls,
    dict(w=161, d="Up the walls: shadows crawl up the pit, handheld",
         set=dict(ground=-96.0), chars=[], hook=h_shadow(-96.0, -4.0),
         cam=("move", (-6, -14, -40), (-6, -14, -10), (0, 0, -60), (0, 0, -20), 22, dict(fstop=10.0, roll1=8)),
         shake=0.7, sfx=[(0.1, "creak", 0.8), (0.5, "whisper", 0.7)]),
    # 61  up the chains.
    dict(w=164, d="up the chains: the shadows climb our chains, camera pushes up",
         set=dict(ground=-96.0), chars=[], hook=h_shadow(-96.0, 14.0),
         cam=("move", (6, -14, -4), (4, -12, 18), (0, 1.6, 6), (0, 1.6, 30), 22, dict(fstop=10.0)),
         shake=0.8, sfx=[(0.1, "chain", 0.9), (0.6, "creak", 0.9)]),
    # 62  Mom's shadow
    dict(w=167, d="Mom's shadow: Nika and Dad see a single shadow, taller than the rest, closing in",
         set=dict(lantern_glow=True), chars=[("nika", "terror", (0.4, -4.0, 0.3), 0, []), ("dad", "terror", (-3.2, -3.0, 0.3), 20, [])],
         hook=h_rope_move,
         cam=("move", (2, -11, 3), (2, -9, 2.6), (0, -4, 4), (1, -5.6, -8), 26, dict(fstop=5.0)),
         sfx=[(0.1, "heartbeat", 1.0), (0.4, "whisper", 0.7)]),
    # 63  had already reached
    dict(w=171, d="our rope: the rope trembles at the edge",
         set=dict(lantern_glow=True), chars=[], hook=h_rope_move,
         cam=("move", (3, -9, 1.5), (2, -7, 0.5), (1, -5.6, -4), (1, -5.6, -10), 30, dict(fstop=3.0)),
         sfx=[(0.2, "creak", 1.0), (0.7, "chain", 0.6)]),
    # 64  and the rope began to move.
    dict(w=174, d="and the rope began to move: rope shivers, camera pushes in, cut to black",
         set=dict(lantern_glow=True), chars=[("nika", "terror", (3.0, -3.6, 0.3), -30, [("tremble", 1.0)])], hook=h_rope_move,
         cam=("move", (3.5, -9, 2.5), (1.6, -6.4, -0.5), (1, -5.6, -3), (1, -5.6, -3), 36, dict(fstop=2.4)),
         shake=0.8, sfx=[(0.0, "heartbeat", 1.0), (0.4, "knock", 1.0), (0.9, "knock", 1.0), (1.4, "knock", 1.0)]),
]

direct(V, SPEC, chain_city, cast)
