"""gloves / "Nobody has ever hugged me..." — Ivy (12), the first touch kills, a street, a staircase, a hug.
Shots keyed to script word indices (audio/words.json), built with rbx.kit2.direct."""
from shotkit import *
from rbx import story
from rbx.story import *
from rbx.kit2 import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)

IVY = (0.0, 4.0, 0.0)
LEO = (-5.0, 4.0, 0.0)


# ================================================================== props
def gloves(ch, col="#ffffff"):
    Mg = mat("glove" + col, hexc(col), 0.6)
    for piv, nm in ((ch.shL, "gL"), (ch.shR, "gR")):
        box(f"{ch.name}_{nm}", (1.1, 1.1, 0.85), (0, 0, -1.12), Mg, 0.12, parent=piv, coll=ch.coll)
    return ch


def car(x, y):
    Mb = M("#d85a4a", 0.35, metal=0.3)
    Mg = mat("carglass2", hexc("#bfe0f0"), 0.05, alpha=0.22)
    box("car_low", (9, 4, 1.7), (x, y, 1.45), Mb, 0.4)
    box("car_roof", (5.2, 3.8, 0.3), (x - 0.4, y, 4.35), Mb, 0.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"car_pil{sx}{sy}", (0.3, 0.3, 1.8), (x - 0.4 + sx * 2.4, y + sy * 1.7, 3.4), Mb, 0.03)
            cyl(f"car_wh{sx}{sy}", 0.9, 0.7, (x + sx * 3.0, y + sy * 2.05, 0.9), M("#151515", 0.7), verts=18, rot=(90, 0, 0))
    plane("car_win", 4.4, 1.8, (x - 0.4, y - 1.75, 3.4), Mg, rot=(90, 0, 0))
    box("car_seat", (1.6, 1.6, 1.6), (x - 1.4, y, 2.5), M("#3a3a44", 0.8), 0.2)
    emit = emitm("#fff6d0", 2.0)
    for sy in (-1, 1):
        sphere(f"car_hl{sy}", 0.35, (x + 4.5, y + sy * 1.3, 1.6), emit, seg=10)


def house(name, x, y, wall, roof, yaw=0.0):
    root = empty(name, (x, y, 0), rot=(0, 0, yaw))
    box(name + "_b", (11, 8, 6.4), (0, 0, 3.2), M(wall, 0.8), 0.15, parent=root)
    for sy, rx in ((-1, 30), (1, -30)):
        box(f"{name}_r{sy}", (12, 5.4, 0.6), (0, sy * 2.3, 7.5), M(roof, 0.7), 0.1, rot=(rx, 0, 0), parent=root)
    box(name + "_d", (1.8, 0.2, 3.4), (0, -4.05, 1.7), M("#6a3a2a", 0.7), 0.04, parent=root)
    for sx in (-1, 1):
        box(f"{name}_w{sx}", (2.0, 0.2, 2.0), (sx * 3.4, -4.05, 3.6), emitm("#ffe4a8", 1.6), 0.03, parent=root)
    box(name + "_ch", (1.2, 1.2, 3.0), (3.4, 1.0, 9.4), M("#8a5a4a", 0.8), 0.05, parent=root)
    return root


def tree(x, y, s=1.0):
    cyl(f"trunk{x}{y}", 0.5 * s, 3.4 * s, (x, y, 1.7 * s), M("#6a4a2a", 0.8), verts=8)
    sphere(f"crown{x}{y}", 2.6 * s, (x, y, 5.0 * s), M("#3f8f3a", 0.9), (1, 1, 1.15), seg=14)


def flower(loc, t_wilt=None):
    root = empty("flower", loc)
    cyl("fl_stem", 0.07, 2.0, (0, 0, 1.0), M("#3f8f3a", 0.8), verts=8, parent=root)
    pet = empty("fl_head", (0, 0, 2.0), parent=root)
    for i in range(6):
        a = math.radians(i * 60)
        sphere(f"fl_p{i}", 0.34, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0), M("#f06a8a", 0.7), (1, 1, 0.5), parent=pet, seg=8)
    sphere("fl_c", 0.25, (0, 0, 0.05), M("#f2c14e", 0.6), parent=pet, seg=8)
    if t_wilt is not None:
        pet.keyframe_insert("rotation_euler", frame=F(t_wilt))
        pet.keyframe_insert("scale", frame=F(t_wilt))
        pet.rotation_euler = (math.radians(100), 0, 0)
        pet.scale = (0.6, 0.6, 0.6)
        pet.keyframe_insert("rotation_euler", frame=F(t_wilt + 0.5))
        pet.keyframe_insert("scale", frame=F(t_wilt + 0.5))
    return root


def cone(name, loc, col="#f4a0c0"):
    root = empty(name, loc)
    cyl(name + "_c", 0.5, 1.6, (0, 0, 0), M("#d8a35a", 0.7), verts=12, r2=0.08, rot=(180, 0, 0), parent=root)
    sphere(name + "_s", 0.62, (0, 0, 0.9), M(col, 0.5), parent=root, seg=12)
    return root


def donut(name, loc):
    root = empty(name, loc)
    cyl(name + "_d", 0.8, 0.45, (0, 0, 0), M("#d8a35a", 0.6), verts=20, rot=(90, 0, 0), parent=root)
    cyl(name + "_g", 0.82, 0.2, (0, 0, 0.12), M("#f08ab0", 0.4), verts=20, rot=(90, 0, 0), parent=root)
    cyl(name + "_h", 0.25, 0.6, (0, 0, 0), M("#101010", 0.9), verts=12, rot=(90, 0, 0), parent=root)
    return root


def hearts(prefix, p0, t0, n=5):
    Mh = mat("heartred", hexc("#ff4a6a"), 0.4, emit=hexc("#ff4a6a"), estr=2.0)
    for i in range(n):
        o = sphere(f"{prefix}{i}", 0.35, p0, Mh, (1, 0.5, 1), seg=8)
        ts = t0 + i * 0.12
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=F(ts))
        o.keyframe_insert("location", frame=F(ts))
        o.scale = (1.0,) * 3
        o.keyframe_insert("scale", frame=F(ts + 0.1))
        o.location = (p0[0] - 4.5 - i * 0.4, p0[1] - 2.0 - (i % 2) * 0.8, p0[2] + 1.2 + i * 0.3)
        o.keyframe_insert("location", frame=F(ts + 0.9))
        o.scale = (0.01,) * 3
        o.keyframe_insert("scale", frame=F(ts + 1.0))


# ================================================================== set
def suburb(t0, t1, place="street", tod="day", open_t=None, door_open=False):
    o = type("O", (), {})()
    if tod == "night":
        world((0.02, 0.03, 0.08), 0.5)
        light("moon", "AREA", (-8, -24, 24), 22000, (0.55, 0.65, 1.0), 26, target=(0, 8, 3))
        warm = 2200
    elif tod == "dawn":
        world((0.7, 0.55, 0.5), 0.8)
        light("sun", "SUN", (0, 0, 60), 2.2, (1.0, 0.72, 0.5), 2.0, rot=(36, 0, 40))
        light("fill", "AREA", (0, -30, 14), 16000, (1.0, 0.85, 0.75), 30, target=(0, 6, 3))
        warm = 600
    else:
        world((0.62, 0.74, 0.92), 1.0)
        light("sun", "SUN", (0, 0, 60), 3.0, (1.0, 0.97, 0.9), 2.0, rot=(50, 0, 30))
        light("fill", "AREA", (0, -30, 16), 20000, (0.85, 0.9, 1.0), 40, target=(0, 6, 3))
        warm = 400
    if place == "street":
        plane("grass", 400, 400, (0, 0, -0.02), M("#5fa04a", 0.9))
        box("road", (300, 9, 0.08), (0, 11, 0.02), M("#4a4a52", 0.85), 0)
        box("walk", (300, 4, 0.1), (0, 5, 0.03), M("#c8c4bc", 0.8), 0)
        for k in range(-8, 9):
            box(f"dash{k}", (3, 0.3, 0.03), (k * 8, 11, 0.09), M("#f2e8a0", 0.7), 0)
        house("hIvy", -16, 24, "#e8eef8", "#4a5a8a")
        house("hLeo", 16, 24, "#f4d8a8", "#8a4a3a")
        house("hF1", -40, 28, "#d8e8d0", "#5a6a4a")
        house("hF2", 42, 30, "#e8d0d8", "#6a4a5a")
        for x, y in ((-28, 14), (-4, 16), (30, 16), (-52, 18), (58, 18)):
            tree(x, y, 1.0)
        car(-4.0, 9.0)
        for k in range(4):
            box(f"fence{k}", (6, 0.2, 1.8), (-30 + k * 6.4, 16, 0.9), M("#f4f4f2", 0.8), 0.03)
    elif place == "stairs":
        plane("hfloor", 60, 60, (0, 8, 0), sets.checker_mat("hallfloor", "#c8b090", "#b89c78", 0.3, 0.7))
        box("hback", (60, 0.5, 20), (0, 24, 10), M("#e8dcc8", 0.9), 0)
        box("hleft", (0.5, 60, 20), (-14, 8, 10), M("#e8dcc8", 0.9), 0)
        box("hright", (0.5, 60, 20), (14, 8, 10), M("#e8dcc8", 0.9), 0)
        for i in range(8):
            box(f"step{i}", (9, 1.6, 0.9 * (i + 1)), (6.0, 6 + i * 1.6, 0.45 * (i + 1)), M("#a0703f", 0.6), 0.05)
            box(f"rail{i}", (0.25, 0.25, 2.0), (1.4, 6 + i * 1.6, 0.9 * (i + 1) + 1.0), M("#5a3a24", 0.6), 0.02)
        box("handrail", (0.3, 13, 0.3), (1.4, 12.4, 5.2), M("#5a3a24", 0.6), 0.03, rot=(-32, 0, 0))
        box("landing", (9, 7, 7.2), (6, 21, 3.6), M("#a0703f", 0.6), 0.05)
        light("hall", "AREA", (0, -6, 16), 16000 + warm, (1.0, 0.9, 0.75), 16, target=(4, 12, 3))
    elif place == "room":
        plane("rfloor", 40, 40, (0, 0, 0), sets.checker_mat("roomfloor", "#c8a070", "#b88c5c", 0.4, 0.6))
        Mw = M("#d8c8e0", 0.9)
        box("rback", (40, 0.5, 14), (0, 14, 7), Mw, 0)
        box("rleft", (0.5, 40, 14), (-16, 0, 7), Mw, 0)
        box("rright", (0.5, 40, 14), (16, 0, 7), Mw, 0)
        box("bed", (9, 12, 2.2), (-8, 8, 1.1), M("#8a6ad0", 0.8), 0.3)
        box("pillow", (4.4, 2.6, 0.9), (-8, 12.4, 2.6), M("#ffffff", 0.9), 0.3)
        box("window", (6, 0.3, 5.4), (6, 13.6, 8), emitm("#bfd8ff" if tod != "dawn" else "#ffd8a0", 2.2 if tod != "night" else 0.4), 0.05)
        box("frame", (3, 0.25, 3.8), (-12, 13.6, 8.6), M("#3a2a1e", 0.6), 0.05)
        box("photo", (2.5, 0.2, 3.2), (-12, 13.45, 8.6), M("#c8b898", 0.8), 0.02)
        box("ribbon", (3.2, 0.3, 0.3), (-12, 13.3, 10.8), M("#050505", 0.8), 0.02)
        sphere("nlamp", 0.5, (-14, 12, 4.4), emitm("#ffd890", 3.0), seg=10)
        light("room", "AREA", (0, -6, 16), 14000 + warm, (1.0, 0.92, 0.8), 14, target=(-4, 8, 2))
    elif place == "door":
        plane("dfloor", 40, 40, (0, 0, 0), sets.checker_mat("hallfloor2", "#c8b090", "#b89c78", 0.3, 0.7))
        box("dwall_l", (10, 0.5, 14), (-9, 14, 7), M("#e8dcc8", 0.9), 0)
        box("dwall_r", (10, 0.5, 14), (9, 14, 7), M("#e8dcc8", 0.9), 0)
        box("dwall_t", (8, 0.5, 5), (0, 14, 11.5), M("#e8dcc8", 0.9), 0)
        box("dframe", (8.6, 0.8, 0.5), (0, 14, 9.2), M("#f4f4f2", 0.6), 0.02)
        hinge = empty("hinge", (-3.6, 14, 0))
        box("door", (7.2, 0.4, 9.0), (3.6, 0, 4.5), M("#7a4a2a", 0.6), 0.05, parent=hinge)
        sphere("knob", 0.3, (6.4, -0.4, 4.4), M("#e2b23a", 0.3, metal=0.9), parent=hinge, seg=8)
        plane("outside", 40, 20, (0, 22, 8), emitm("#fff0d0", 2.5), rot=(90, 0, 0))
        if door_open:
            hinge.rotation_euler = (0, 0, math.radians(-100))
        elif open_t is not None:
            hinge.keyframe_insert("rotation_euler", frame=F(t0 + open_t))
            hinge.rotation_euler = (0, 0, math.radians(-100))
            hinge.keyframe_insert("rotation_euler", frame=F(t0 + open_t + 0.3))
        light("dhall", "AREA", (0, -6, 14), 12000 + warm, (1.0, 0.92, 0.8), 14, target=(0, 10, 3))
    elif place == "kitchen":
        plane("kfloor", 40, 40, (0, 0, 0), sets.checker_mat("kfl", "#f2ece0", "#d8cdb8", 0.3, 0.4))
        box("kback", (40, 0.5, 14), (0, 14, 7), M("#bfe0d0", 0.9), 0)
        box("table", (9, 6, 0.5), (0, 6, 3.4), M("#a0703f", 0.6), 0.06)
        for sx in (-1, 1):
            for sy in (-1, 1):
                cyl(f"tl{sx}{sy}", 0.3, 3.2, (sx * 4.0, 6 + sy * 2.5, 1.6), M("#6a4222", 0.6), verts=8)
        light("kit", "AREA", (0, -6, 16), 18000, (1.0, 0.95, 0.85), 14, target=(0, 6, 3))
    return o


def h_door_open(t_off):
    def f(ctx):
        pass
    return f


# ================================================================== cast
def mk(name, glove=True, **kw):
    base = mkcast(name, **kw)

    def f(t0, t1, expr="neutral", loc=(0, 0, 0), rot=0.0):
        ch = base(t0, t1, expr, loc, rot)
        if glove:
            gloves(ch)
        return ch
    return f


cast = dict(
    ivy=mk("Ivy", skin="#f1dfc6", shirt="#9b8fd6", pants="#3a3a4a", hair="bob", hair_color="#d8a050", face="girl",
           sleeves="long", scale=0.98),
    leo=mk("Leo", glove=False, skin="#e0b890", shirt="#f08a3a", pants="#2f4f7a", hair="messy", hair_color="#3a2418", face="kid",
           scale=0.98),
    mom=mk("Mom", skin="#f1dfc6", shirt="#4fa860", pants="#3a3a4a", hair="bob", hair_color="#6a3a1e", face="girl",
           sleeves="long", scale=1.1),
    k1=mk("K1", skin="#d9b48f", shirt="#e8574a", pants="#2f3f7a", hair="short", hair_color="#2a1d16", face="plain", sleeves="long", scale=0.9),
    k2=mk("K2", skin="#a8714a", shirt="#4aa5e8", pants="#38404e", hair="bob", hair_color="#1d1714", face="girl", sleeves="long", scale=0.9),
    k3=mk("K3", skin="#f5d6b8", shirt="#f2c14e", pants="#3a5a8a", hair="messy", hair_color="#e0c060", face="plain", sleeves="long", scale=0.85),
)


# ================================================================== special hooks
def hf_flower(ctx):
    flower((0.4, -0.5, 3.4), ctx["t0"] + 0.9)


def hf_hearts(ctx):
    hearts("ht", (-4.0, 8.2, 3.6), ctx["t0"] + 0.1, 5)


def hf_glove_fly(ctx):
    t0, t1 = ctx["t0"], ctx["t1"]
    g = box("lostglove", (1.1, 1.1, 0.85), (1.0, 4.4, 4.0), M("#ffffff", 0.6), 0.12)
    g.keyframe_insert("location", frame=F(t0 + 0.2))
    g.keyframe_insert("rotation_euler", frame=F(t0 + 0.2))
    g.location = (3.2, 4.0, 0.6)
    g.rotation_euler = (math.radians(300), math.radians(60), 0)
    g.keyframe_insert("location", frame=F(t0 + 0.9))
    g.keyframe_insert("rotation_euler", frame=F(t0 + 0.9))


def hf_cones(ctx):
    cone("ic1", (-0.8, 5.4, 4.6), "#f4a0c0")
    cone("ic2", (1.6, 5.4, 4.6), "#a0d8f4")


def hf_donuts(ctx):
    donut("dn1", (-0.4, 4.2, 4.8))
    donut("dn2", (0.9, 4.2, 4.6))


# ================================================================== the shots
SPEC = [
    # 1 HOOK
    dict(w=0, d="HOOK: Ivy alone in a ring of empty pavement while gloved kids keep far away, camera circles",
         set=dict(place="street"),
         chars=[("ivy", "worried", (0, 3.0, 0.1), 0, [("act", "cross", 0.2)]),
                ("k1", "scared", (-10, 3.6, 0.1), 90, []), ("k2", "scared", (10, 3.6, 0.1), -90, []),
                ("k3", "worried", (0, 14, 0.1), 0, [])],
         cam=("orbit", (0, 3.0, 4.0), 12.0, -50, 70, 4, 26, dict(fstop=5.0)), crash=(0.4, 26, 18, 0.3),
         sfx=[(0, "whoosh", 0.7), (0.3, "wind", 0.6)]),
    # 2 me.
    dict(w=4, d="me.: Ivy's lonely face, slow push",
         set=dict(place="street"), chars=[("ivy", "sleepy", (0, 3.0, 0.1), 0, [("pose", 0, dict(head=(0, 12, 0)))])],
         cam=("push", (0, 3.0, 4.8), 9.0, 4.8, 12, 2, 36, dict(yaw1=-8)), sfx=[(0.3, "wind", 0.5)]),
    # 3 Whoever touches you
    dict(w=5, d="Whoever touches you: two bare fingers almost touch, red flash",
         set=dict(place="street"), chars=[("ivy", "worried", (0, 3.0, 0.1), 0, [("pose", 0, dict(armR=(80, -10)))]),
                                           ("leo", "smile", (2.6, 3.0, 0.1), -90, [("pose", 0, dict(armL=(80, -10)))])],
         lights=[("POINT", (1.2, 2, 4), 2500, (1.0, 0.2, 0.2), 0.5, (1.2, 3, 3.6))],
         cam=("move", (1.2, -2.8, 4.0), (1.2, 0.2, 3.8), (1.2, 3, 3.6), (1.2, 3, 3.6), 50, dict(fstop=1.8)),
         sfx=[(0.1, "heartbeat", 0.9), (0.5, "rise", 0.5)]),
    # 4 first dies the next day.
    dict(w=8, d="first dies the next day: a flower brushed by a bare hand droops and wilts",
         set=dict(place="street"), chars=[], hook=hf_flower,
         cam=("move", (3, -2.0, 4.6), (1.2, -0.6, 5.0), (0.4, -0.5, 5.4), (0.4, -0.5, 5.2), 40, dict(fstop=2.2)),
         crash=(1.0, 40, 52, 0.3), sfx=[(0.8, "sizzle", 0.4), (1.0, "heartbeat", 0.9), (1.8, "wind", 0.7)]),
    # 5 So we wear gloves.
    dict(w=13, d="So we wear gloves: every kid pulls white gloves on, tight pop",
         set=dict(place="street"),
         chars=[("k1", "neutral", (-8, 4, 0.1), 0, [("act", "hold", 0.1)]), ("k2", "neutral", (-3, 4, 0.1), 0, [("act", "hold", 0.2)]),
                ("ivy", "smile", (3, 4, 0.1), 0, [("act", "hold", 0.3)]), ("k3", "neutral", (8, 4, 0.1), 0, [("act", "hold", 0.4)])],
         cam=("move", (-12, -8, 2.4), (12, -8, 3.2), (-6, 4, 2.0), (6, 4, 2.4), 30, dict(fstop=3.5)),
         sfx=[(0.1, "pop", 0.6), (0.3, "pop", 0.6), (0.5, "pop", 0.6), (0.7, "pop", 0.6)]),
    # 6 We wave from
    dict(w=17, d="We wave from: street of waving kids far apart, wide",
         set=dict(place="street"),
         chars=[("ivy", "smile", (0, 4, 0.1), 0, [("act", "wave", 0.1)]), ("k1", "smile", (-16, 4, 0.1), 0, [("act", "wave", 0.2)]),
                ("k2", "smile", (16, 4, 0.1), 0, [("act", "wave", 0.3)])],
         cam=("move", (0, -30, 6), (0, -24, 8), (0, 4, 3), (0, 4, 4), 24, dict(fstop=7.0)), sfx=[(0.2, "whoosh", 0.4)]),
    # 7 10 steps away.
    dict(w=20, d="10 steps away: Ivy counts 10 steps backward, camera tracks, 10 pops",
         set=dict(place="street"),
         chars=[("ivy", "happy", (0, 4, 0.1), 0, [("walk", (0, 4, 0.1), 2.0), ("act", "wave", 0.0)]),
                ("k1", "smile", (-12, 4, 0.1), 90, [("act", "wave", 0.0)])],
         fx=[("text", "10", (-6, 3, 9), 0.8, 3.4, "#ffe14a")],
         cam=("move", (8, -8, 3), (-2, -10, 4), (2, 4, 3), (-6, 4, 3), 26, dict(fstop=5.0)), crash=(0.8, 26, 18, 0.15),
         sfx=[(0.8, "pop", 0.7), (0.9, "ding", 0.5)]),
    # 8 Mom blows me kisses
    dict(w=23, d="Mom blows me kisses: Mom in the car window, hearts pop",
         set=dict(place="street"), chars=[("mom", "happy", (-5.4, 8.3, 0.6), 0, [("pose", 0, dict(armR=(150, -10))), ("act", "wave", 0.3, "happy")])], hook=hf_hearts,
         cam=("push", (-5.4, 8.3, 4.0), 12.0, 7.5, -10, 6, 30, dict(yaw1=-24)), sfx=[(0.1, "sparkle", 0.6), (0.4, "pop", 0.4)]),
    # 9 through the car window.
    dict(w=27, d="through the car window: Ivy outside the glass, hand pressed to it, Mom inside",
         set=dict(place="street"),
         chars=[("ivy", "sleepy", (-5.4, 6.6, 0.1), 0, [("pose", 0, dict(armR=(95, -4)))]),
                ("mom", "cry", (-5.4, 8.8, 0.6), 180, [("act", "reach", 0.1)])],
         cam=("move", (-9, 2, 5), (-8, 3.4, 4.6), (-5.4, 7.6, 3.6), (-5.4, 7.6, 3.6), 44, dict(fstop=2.0)),
         crash=(0.9, 44, 56, 0.4), sfx=[(0.3, "squeak", 0.4), (1.0, "sniff", 0.6)]),
    # 10 I'm Ivy. I'm 12
    dict(w=31, d="I'm Ivy. I'm 12: hero orbit, 12 pops",
         set=dict(place="street"), chars=[("ivy", "smile", (0, 4, 0.1), 0, [("act", "wave", 0.0), ("talk",)])],
         fx=[("text", "12", (3.0, 2.0, 8.4), 0.95, 3.2, "#ffe14a"), ("sparkle", (3.0, 1.8, 8.6), 0.95, 1.2, 10)],
         cam=("orbit", (0, 4, 4.0), 9.0, -28, 24, -8, 26), crash=(0.9, 26, 19, 0.14),
         sfx=[(0, "whoosh", 0.5), (0.95, "pop", 0.8), (0.95, "ding", 0.6)]),
    # 11 and I've never been
    dict(w=35, d="and I've never been: Ivy hugs herself in the middle of the empty road",
         set=dict(place="street"), chars=[("ivy", "sleepy", (0, 4, 0.1), 0, [("act", "cross", 0.1), ("pose", 0.2, dict(torso=(0, 8, 0), head=(0, 14, 0)))])],
         cam=("push", (0, 4, 3.8), 11.0, 6.0, 20, 4, 28, dict(yaw1=-14)), sfx=[(0.3, "wind", 0.5)]),
    # 12 touched by anyone.
    dict(w=39, d="touched by anyone: pull back until Ivy is a small dot in a huge empty street",
         set=dict(place="street"), chars=[("ivy", "worried", (0, 6, 0.1), 0, [("act", "cross", 0.0)])],
         cam=("move", (0, -4, 4), (0, -40, 18), (0, 6, 4), (0, 8, 4), 26, dict(fstop=9.0)), sfx=[(0.2, "wind", 0.7), (0.8, "rise", 0.4)]),
    # 13 Then Leo moved in
    dict(w=42, d="Then Leo moved in: Leo bursts into frame carrying a box, bouncy",
         set=dict(place="street"), chars=[("leo", "joy", (-16, 20, 0.1), 0, [("run", (-14, 12, 0.1))])],
         cam=("move", (-8, 2, 3), (-12, 8, 4), (-14, 20, 3), (-14, 12, 4), 26, dict(fstop=4.0)), crash=(0.4, 26, 18, 0.2),
         shake=0.4, sfx=[(0.1, "boing", 0.6), (0.2, "footsteps", 0.6)]),
    # 14 next door.
    dict(w=46, d="next door: the two houses side by side, Leo waves from his porch",
         set=dict(place="street"), chars=[("leo", "happy", (16, 14, 0.1), 0, [("act", "wave", 0.1)]), ("ivy", "gasp", (-16, 14, 0.1), 0, [])],
         cam=("move", (0, -14, 6), (0, -20, 8), (0, 24, 5), (0, 24, 6), 22, dict(fstop=8.0)), sfx=[(0.3, "ding", 0.5)]),
    # 15 He didn't care about
    dict(w=48, d="He didn't care about: Leo strides along the sidewalk, bare hands swinging",
         set=dict(place="street"), chars=[("leo", "smug", (-12, 5, 0.1), 90, [("walk", (12, 5, 0.1), 2.6)]),
                                           ("k1", "scared", (-4, 14, 0.1), 0, [("act", "recoil", 0.3)])],
         cam=("move", (-14, -3, 2.4), (6, -3, 3.0), (-8, 5, 3), (6, 5, 3.4), 26, dict(fstop=4.5)),
         sfx=[(0.1, "footsteps", 0.8)]),
    # 16 the rule.
    dict(w=52, d="the rule: a NO TOUCHING sign, Leo walks past and flicks it",
         set=dict(place="street"), chars=[("leo", "wink", (-3, 5, 0.1), 90, [("walk", (4, 5, 0.1), 2.0)])],
         hook=lambda c: [box("signpost", (0.3, 0.3, 6), (0, 7, 3), M("#3a2a20", 0.8), 0.02),
                         box("signbd", (4, 0.3, 2.4), (0, 6.8, 6.2), M("#f4f4f2", 0.7), 0.05),
                         text("signtx", "NO TOUCHING", (0, 6.5, 6.2), 0.5, M("#c02a2a", 0.6))],
         cam=("move", (-6, -2, 3), (2, -3, 4), (0, 6.5, 6), (0, 6.5, 6), 30, dict(fstop=3.0)), sfx=[(0.5, "click", 0.5)]),
    # 17 He just wanted a friend.
    dict(w=54, d="He just wanted a friend: Leo holds out his bare hand to Ivy, hopeful",
         set=dict(place="street"), chars=[("leo", "smile", (-2.6, 4, 0.1), -90, [("pose", 0, dict(armR=(95, -4))), ("talk",)]),
                                           ("ivy", "worried", (2.6, 4, 0.1), 90, [])],
         cam=("move", (4, -7, 4.6), (2, -6, 4.8), (0, 4, 4.2), (0, 4, 4.2), 34, dict(fstop=2.6)), sfx=[(0.5, "sparkle", 0.5)]),
    # 18 Yesterday,
    dict(w=59, d="Yesterday: the staircase, golden afternoon light, Ivy at the top",
         set=dict(place="stairs"), chars=[("ivy", "neutral", (6.0, 18, 7.4), 0, [])],
         cam=("move", (6, 0, 4), (6, 2, 6), (6, 18, 7), (6, 18, 7), 26, dict(fstop=5.0)), sfx=[(0.1, "creak", 0.4)]),
    # 19 I tripped on the stairs.
    dict(w=60, d="I tripped on the stairs: Ivy trips and tumbles down, camera tracks the fall",
         set=dict(place="stairs"),
         chars=[("ivy", "scream", (6.0, 16.4, 6.6), 0, [("pose", 0.0, dict(armL=(140, 30), armR=(140, 30), torso=(0, 26, 0))),
                                                         ("pose", 0.6, dict(loc=(6.0, 10.4, 3.2), armL=(160, 30), armR=(160, 30), torso=(0, 40, 0))),
                                                         ("pose", 1.4, dict(loc=(6.0, 7.4, 1.0), torso=(0, 60, 0)))])],
         cam=("move", (6, 30, 8), (6, 12, 6), (6, 16, 7), (6, 7, 1), 26, dict(fstop=4.0)), crash=(0.3, 26, 18, 0.2), shake=0.6,
         sfx=[(0.2, "gasp", 0.8), (0.4, "thud", 0.9), (0.8, "thud", 0.8), (1.2, "thud", 0.9), (0.3, "scream_kid", 0.4)]),
    # 20 Leo grabbed my hand.
    dict(w=65, d="Leo grabbed my hand: a bare hand catches Ivy, her glove flies off",
         set=dict(place="stairs"),
         chars=[("ivy", "terror", (3.6, 10.0, 4.4), 90, [("pose", 0, dict(armL=(100, 40)))]),
                ("leo", "gasp", (1.6, 10.0, 3.0), -90, [("pose", 0, dict(armR=(100, -6)))])], hook=hf_glove_fly,
         cam=("move", (3.6, 6, 5), (2.8, 7.4, 4.6), (2.6, 10, 3.8), (2.6, 10, 3.8), 40, dict(fstop=2.2)), crash=(0.2, 40, 54, 0.2),
         sfx=[(0.2, "pop", 0.8), (0.25, "gasp", 0.9), (0.6, "thud", 0.4)]),
    # 21 Everyone froze.
    dict(w=69, d="Everyone froze: neighbours frozen in a wide shot, stillness",
         set=dict(place="street"),
         chars=[("k1", "terror", (-12, 8, 0.1), 0, []), ("k2", "terror", (12, 9, 0.1), 0, []), ("k3", "terror", (0, 12, 0.1), 0, []),
                ("ivy", "terror", (-1.4, 4, 0.1), 90, [("pose", 0, dict(armL=(100, 40)))]), ("leo", "neutral", (1.4, 4, 0.1), -90, [])],
         cam=("move", (0, -22, 5), (0, -16, 6), (0, 6, 3), (0, 6, 4), 24, dict(fstop=7.0)), hand=0.1,
         sfx=[(0, "crickets", 0.7), (0.3, "heartbeat", 0.8)]),
    # 22 Leo shrugged.
    dict(w=71, d="Leo shrugged: Leo's casual shrug, big grin",
         set=dict(place="street"), chars=[("leo", "grin", (0, 4, 0.1), 0, [("act", "shrug", 0.2, "grin")])],
         cam=("push", (0, 4, 4.6), 8.5, 5.4, -12, 0, 30, dict(yaw1=8)), sfx=[(0.3, "whoosh", 0.3)]),
    # 23 Now we are friends.
    dict(w=73, d="Now we are friends: Leo beams, Ivy tentative smile, two-shot",
         set=dict(place="street"), chars=[("leo", "joy", (-2.2, 4, 0.1), 30, [("talk",), ("act", "cheer", 0.3)]),
                                           ("ivy", "smile", (2.2, 4, 0.1), -30, [])],
         cam=("orbit", (0, 4, 4.4), 9.0, -22, 26, -4, 28), sfx=[(0.3, "sparkle", 0.5), (0.6, "ding", 0.5)]),
    # 24 I couldn't breathe.
    dict(w=77, d="I couldn't breathe: dolly-zoom on Ivy gasping, world warping",
         set=dict(place="street"), chars=[("ivy", "terror", (0, 4, 0.1), 0, [("act", "hands_face", 0.1)])],
         cam=("move", (0, -16, 4.6), (0, -7, 4.6), (0, 4, 4.6), (0, 4, 4.6), 18, dict(fstop=3.0, lens1=42)), crash=(0.3, 18, 34, 0.8),
         shake=0.5, sfx=[(0.2, "gasp", 0.9), (0.8, "heartbeat", 1.0)]),
    # 25 He had 24 hours left.
    dict(w=80, d="He had 24 hours left: 24:00 hangs over cheerful Leo",
         set=dict(place="street"), chars=[("leo", "joy", (0, 4, 0.1), 0, [("act", "wave", 0.0)])],
         fx=[("text", "24:00", (0, 2.4, 9.4), 0.2, 2.6, "#ff4a3a")],
         cam=("push", (0, 4, 5.0), 11.0, 7.0, 6, 6, 28, dict(yaw1=-8)), crash=(0.2, 28, 20, 0.2),
         sfx=[(0.2, "boom", 0.8), (0.4, "ding", 0.6), (1.2, "heartbeat", 0.8)]),
    # 26 So I stayed with him.
    dict(w=85, d="So I stayed with him: the two sit on the porch steps, Ivy beside Leo",
         set=dict(place="street", tod="dawn"),
         chars=[("leo", "smile", (-1.4, 18, 1.6 - 1.9 + 0.3), 0, [("pose", 0, dict(legL=(85, 3), legR=(85, -3), armL=(25, 6), armR=(25, 6)))]),
                ("ivy", "worried", (1.6, 18, 1.6 - 1.9 + 0.3), 0, [("pose", 0, dict(legL=(85, 3), legR=(85, -3), armL=(25, 6), armR=(25, 6), head=(0, 8, 0)))])],
         hook=lambda c: box("porch", (8, 4, 1.6), (0, 19, 0.8), M("#c8b898", 0.7), 0.05),
         cam=("push", (0, 18, 3.6), 14.0, 8.0, -18, 6, 28, dict(yaw1=12)), sfx=[(0.2, "wind", 0.4)]),
    # 27 We ate ice cream.
    dict(w=90, d="We ate ice cream: kitchen table, cones, laughing, crash cuts",
         set=dict(place="kitchen"),
         chars=[("leo", "joy", (-2.4, 4.4, 0.0), 30, [("talk",), ("act", "cheer", 0.2)]), ("ivy", "happy", (2.4, 4.4, 0.0), -30, [("talk",)])],
         hook=hf_cones,
         cam=("orbit", (0, 6, 4.6), 10.0, -34, 30, -4, 28), sfx=[(0.1, "sparkle", 0.5), (0.5, "pop", 0.5), (0.9, "cheer", 0.3)]),
    # 28 At midnight,
    dict(w=94, d="At midnight: a clock strikes twelve, the room goes blue",
         set=dict(place="room", tod="night"), chars=[],
         hook=lambda c: [box("wclock", (2.6, 0.3, 2.6), (0, 13.6, 10.4), M("#f6f0e0", 0.5), 0.1),
                         box("wc_h", (0.14, 0.1, 1.0), (0, 13.4, 10.9), M("#101010"), 0.02)],
         cam=("move", (0, -4, 8), (0, 4, 10), (0, 13.6, 10.4), (0, 13.6, 10.4), 30, dict(fstop=3.0)),
         sfx=[(0, "bell", 0.8), (0.5, "bell", 0.8), (0.9, "heartbeat", 0.7)]),
    # 29 I sobbed into my pillow.
    dict(w=96, d="I sobbed into my pillow: Ivy curled on the bed, shoulders shaking, cold light",
         set=dict(place="room", tod="night"),
         chars=[("ivy", "cry", (-8, 8, 2.2), 0, [("pose", 0, dict(torso=(0, 50, 0), head=(0, 30, 0), armL=(100, 30), armR=(100, 30), legL=(70, 3), legR=(70, 3))), ("tremble", 1.0)])],
         cam=("move", (4, -4, 6), (-2, -2, 6), (-8, 8, 3.4), (-8, 8, 3.4), 30, dict(fstop=2.6)), hand=0.3,
         sfx=[(0.2, "sniff", 0.8), (0.8, "shiver", 0.6)]),
    # 30 Morning came.
    dict(w=101, d="Morning came: sunrise gold through the window, dust floating",
         set=dict(place="room", tod="dawn"), chars=[("ivy", "sleepy", (-8, 8, 2.2), 0, [("pose", 0, dict(torso=(0, 20, 0), legL=(70, 3), legR=(70, 3)))])],
         cam=("move", (2, -6, 5), (6, -4, 8), (6, 13, 8), (6, 13, 8), 26, dict(fstop=4.0)), sfx=[(0.2, "sparkle", 0.5), (0.6, "wind", 0.3)]),
    # 31 Someone knocked.
    dict(w=103, d="Someone knocked: Ivy freezes, the door shakes with three knocks",
         set=dict(place="door"), chars=[("ivy", "scared", (0, 4, 0.0), 180, [("act", "recoil", 0.2)])],
         cam=("move", (4, -2, 4), (1, 4, 5), (0, 14, 5), (0, 14, 5), 28, dict(fstop=4.0)), crash=(0.3, 28, 20, 0.15),
         sfx=[(0.3, "knock", 1.0), (0.7, "knock", 1.0), (1.0, "knock", 1.0)]),
    # 32 It was Leo, alive,
    dict(w=105, d="It was Leo, alive: the door swings open, bright light, Leo grinning",
         set=dict(place="door", open_t=0.05), chars=[("leo", "joy", (0, 18, 0.0), 0, [("act", "wave", 0.0)]), ("ivy", "gasp", (0, 4, 0.0), 180, [])],
         hook=lambda c: None,
         cam=("move", (2, 2, 4), (0, 8, 5), (0, 16, 5), (0, 18, 5), 24, dict(fstop=5.0)), crash=(0.2, 24, 16, 0.3),
         sfx=[(0.1, "door", 0.8), (0.3, "sparkle", 0.8), (0.4, "gasp", 0.6)]),
    # 33 holding two donuts.
    dict(w=109, d="holding two donuts: donuts close-up, sprinkles of light",
         set=dict(door_open=True, place="door"), chars=[("leo", "happy", (0, 8, 0.0), 0, [("pose", 0, dict(armL=(95, -8), armR=(95, 8)))])], hook=hf_donuts,
         cam=("move", (2, 1, 5.6), (0.4, 3, 5.0), (0.2, 4.2, 4.7), (0.2, 4.2, 4.7), 44, dict(fstop=2.0)), sfx=[(0.2, "pop", 0.6)]),
    # 34 I stared at him.
    dict(w=112, d="I stared at him: Ivy staring, then a trembling smile",
         set=dict(door_open=True, place="door"), chars=[("ivy", "gasp", (0, 4, 0.0), 0, [("talk",)])],
         cam=("push", (0, 4, 4.8), 9.0, 4.6, 8, 2, 38, dict(yaw1=-8)), sfx=[(0.3, "heartbeat", 0.8)]),
    # 35 How?
    dict(w=116, d="How?: crash zoom on Ivy's wide eyes",
         set=dict(door_open=True, place="door"), chars=[("ivy", "shock", (0, 4, 0.0), 0, [("talk",)])],
         cam=("push", (0, 4, 4.9), 7.0, 4.2, 0, 0, 40, dict(fstop=1.8)), crash=(0.1, 40, 62, 0.5), sfx=[(0.1, "boom", 0.7)]),
    # 36 Then mom burst
    dict(w=117, d="Then mom burst: the door slams wide, Mom bursts in, shake",
         set=dict(door_open=True, place="door"), chars=[("mom", "cry", (0, 20, 0.0), 0, [("run", (0, 8, 0.0))]), ("ivy", "gasp", (-3, 4, 0.0), 0, [("act", "recoil", 0.4)])],
         cam=("move", (0, -2, 4), (0, 2, 5), (0, 14, 5), (0, 14, 5), 24, dict(fstop=4.5)), shake=0.9,
         sfx=[(0.0, "crash", 0.9), (0.1, "footsteps", 0.8)]),
    # 37 through the door, crying.
    dict(w=120, d="through the door, crying: Mom's tear-streaked face close",
         set=dict(door_open=True, place="door"), chars=[("mom", "cry", (0, 8, 0.0), 0, [("act", "hands_face", 0.3)])],
         cam=("push", (0, 8, 5.2), 9.0, 5.0, -8, 2, 40, dict(yaw1=8)), sfx=[(0.3, "sniff", 0.8)]),
    # 38 It only works once,
    dict(w=124, d="It only works once: Mom grips Ivy's shoulders, grave",
         set=dict(door_open=True, place="door"), chars=[("mom", "worried", (0, 6.6, 0.0), 0, [("pose", 0, dict(armL=(80, 14), armR=(80, 14))), ("talk",)]),
                                         ("ivy", "worried", (0, 4.0, 0.0), 180, [])],
         cam=("move", (4, -3, 5), (2, -2, 5), (0, 5.4, 4.8), (0, 5.4, 4.8), 34, dict(fstop=2.6)), sfx=[(0.3, "whisper", 0.7)]),
    # 39 she whispered.
    dict(w=128, d="she whispered: macro on Mom's lips",
         set=dict(door_open=True, place="door"), chars=[("mom", "worried", (0, 6.6, 0.0), 0, [("talk",)])],
         cam=("push", (0, 6.6, 5.4), 6.0, 3.6, 0, 0, 52, dict(fstop=1.8)), sfx=[(0.1, "whisper", 1.0), (0.6, "heartbeat", 0.8)]),
    # 40 The first touch.
    dict(w=130, d="The first touch: Mom's gloved hands tremble, close",
         set=dict(door_open=True, place="door"), chars=[("mom", "cry", (0, 6.6, 0.0), 0, [("pose", 0, dict(armL=(90, 6), armR=(90, 6))), ("tremble", 1.5)])],
         cam=("move", (2, 0, 3.8), (0.6, 3, 4.0), (0, 6, 3.6), (0, 6, 3.6), 48, dict(fstop=1.8)), sfx=[(0.2, "shiver", 0.9)]),
    # 41 Your father did it
    dict(w=133, d="Your father did it: tilt to the framed photo of Dad with a black ribbon",
         set=dict(place="room", tod="night"), chars=[],
         cam=("move", (-6, -2, 3), (-10, 4, 8), (-12, 13.5, 6), (-12, 13.5, 8.6), 30, dict(fstop=2.8)), sfx=[(0.2, "wind", 0.6), (0.7, "heartbeat", 0.7)]),
    # 42 when you were born.
    dict(w=137, d="when you were born: warm glow, a baby bundle and a big hand, flash",
         set=dict(place="room", tod="dawn"), chars=[],
         hook=lambda c: [box("bundle", (1.6, 2.4, 1.2), (0, 6, 3.2), M("#f4ecd8", 0.9), 0.4),
                         sphere("babyhead", 0.55, (0, 7.3, 3.8), M("#f1dfc6", 0.6), seg=12),
                         sparkle_on("born", (0, 6, 4.4), c["t0"] + 0.3, 1.4, 14, seed=3)],
         cam=("push", (0, 6.4, 3.6), 9.0, 5.0, 10, 14, 30, dict(yaw1=-8)), sfx=[(0.2, "sparkle", 0.8), (0.4, "ding", 0.6)]),
    # 43 My throat burned.
    dict(w=141, d="My throat burned: Ivy's face, tears welling, push",
         set=dict(door_open=True, place="door"), chars=[("ivy", "cry", (0, 4, 0.0), 0, [("act", "hands_face", 0.2)])],
         cam=("push", (0, 4, 4.8), 8.0, 4.4, 10, 2, 42, dict(fstop=1.9)), sfx=[(0.2, "sniff", 0.8), (0.8, "heartbeat", 0.9)]),
    # 44 He died the next day.
    dict(w=144, d="He died the next day: candle by the photo, the flower on the shelf wilts",
         set=dict(place="room", tod="night"), chars=[], hook=lambda c: flower((-10.6, 11.4, 0.0), c["t0"] + 0.6),
         cam=("move", (-8, 4, 4), (-10, 8, 2.6), (-12, 13.5, 8), (-11, 11.4, 2.2), 30, dict(fstop=2.6)), sfx=[(0.2, "wind", 0.6), (1.0, "sizzle", 0.3)]),
    # 45 We just never told you
    dict(w=149, d="We just never told you: Mom, ashamed, looks down",
         set=dict(door_open=True, place="door"), chars=[("mom", "cry", (0, 6.6, 0.0), 0, [("pose", 0, dict(head=(0, 26, 0))), ("talk",)])],
         cam=("push", (0, 6.6, 4.6), 9.0, 5.6, -12, 4, 32, dict(yaw1=10)), sfx=[(0.3, "whisper", 0.6)]),
    # 46 the rest.
    dict(w=154, d="the rest: Ivy and Mom, a beat of silence",
         set=dict(door_open=True, place="door"), chars=[("mom", "cry", (-2.6, 6.6, 0.0), 30, []), ("ivy", "sleepy", (2.6, 5.0, 0.0), -30, [])],
         cam=("orbit", (0, 6, 4.4), 10.0, -30, 30, -2, 26), hand=0.2, sfx=[(0.3, "heartbeat", 0.8)]),
    # 47 12 years.
    dict(w=156, d="12 years: 12 YEARS pops huge over the gloves",
         set=dict(door_open=True, place="door"), chars=[("ivy", "worried", (0, 5.0, 0.0), 0, [("pose", 0, dict(armL=(90, 6), armR=(90, 6)))])],
         fx=[("text", "12 YEARS", (0, 2.0, 9.6), 0.15, 2.8, "#ffffff")],
         cam=("push", (0, 5.0, 4.6), 10.0, 6.4, 0, 4, 28), crash=(0.15, 28, 18, 0.2), sfx=[(0.15, "boom", 0.8)]),
    # 48 12 years of gloves,
    dict(w=158, d="12 years of gloves: macro on white gloves, a hundred pairs on a shelf",
         set=dict(place="room"), chars=[],
         hook=lambda c: [box(f"gl{i}", (1.1, 1.1, 0.85), (-6 + (i % 6) * 1.5, 13.0, 3.0 + (i // 6) * 1.3), M("#ffffff", 0.6), 0.12) for i in range(18)],
         cam=("move", (-8, 8, 3.6), (4, 8, 4.6), (-6, 13, 4), (2, 13, 5), 34, dict(fstop=2.4)), sfx=[(0.2, "rustle" if False else "click", 0.5)]),
    # 49 waves, and kisses
    dict(w=162, d="waves, and kisses: a lonely wave from far away, kiss hearts through the car window",
         set=dict(place="street"), chars=[("ivy", "sleepy", (0, 6, 0.1), 0, [("act", "wave", 0.0)])], hook=hf_hearts,
         cam=("move", (0, -22, 5), (-4, -14, 4), (0, 6, 4), (-4, 8, 4), 24, dict(fstop=6.0)), sfx=[(0.2, "sparkle", 0.5), (0.6, "wind", 0.5)]),
    # 50 through glass.
    dict(w=165, d="through glass: Ivy's hand on the cold car window, a reflection of her face",
         set=dict(place="street"), chars=[("ivy", "cry", (-5.4, 6.6, 0.1), 0, [("pose", 0, dict(armR=(95, -4)))]), ("mom", "cry", (-5.4, 8.8, 0.6), 180, [])],
         cam=("move", (-8, 3, 5), (-6.4, 5, 4.6), (-5.4, 7.6, 3.6), (-5.4, 7.6, 3.6), 46, dict(fstop=2.0)), crash=(0.6, 46, 58, 0.4),
         sfx=[(0.2, "squeak", 0.5), (0.8, "heartbeat", 0.9)]),
    # 51 I ran to mom
    dict(w=167, d="I ran to mom: Ivy sprints, camera tracks from the front, wind",
         set=dict(door_open=True, place="door"), chars=[("ivy", "scream", (0, 2.0, 0.0), 180, [("run", (0, 14, 0.0))]), ("mom", "cry", (0, 10.0, 0.0), 0, [("pose", 0, dict(armL=(90, 30), armR=(90, 30)))])],
         cam=("move", (4, -4, 3), (4, 8, 3), (0, 10, 3), (0, 10, 3), 24, dict(fstop=4.5)), shake=0.6, sfx=[(0, "footsteps", 1.0), (0.2, "wind", 0.5)]),
    # 52 and for the first time,
    dict(w=171, d="and for the first time: the gap closes, slow motion, music swells",
         set=dict(door_open=True, place="door", tod="dawn"), chars=[("ivy", "cry", (-1.8, 7.0, 0.0), 180, [("pose", 0, dict(armL=(100, 30), armR=(100, 30)))]),
                                                     ("mom", "cry", (1.8, 7.0, 0.0), 0, [("pose", 0, dict(armL=(100, 30), armR=(100, 30)))])],
         cam=("push", (0, 7, 4.4), 10.0, 7.0, 0, 2, 30, dict(yaw1=20)), sfx=[(0.5, "rise", 0.8), (1.0, "sparkle", 0.6)]),
    # 53 she held me back.
    dict(w=176, d="she held me back: the hug, golden orbit, light blooms, fade out",
         set=dict(door_open=True, place="door", tod="dawn"), chars=[("ivy", "cry", (-0.6, 7.0, 0.0), 90, [("pose", 0, dict(armL=(80, -30), armR=(80, -30)))]),
                                                     ("mom", "relief", (0.6, 7.0, 0.0), -90, [("pose", 0, dict(armL=(80, -30), armR=(80, -30)))])],
         lights=[("POINT", (0, 3, 9), 6000, (1.0, 0.85, 0.6), 0.8, (0, 7, 4))],
         fx=[("sparkle", (0, 7, 5), 0.3, 2.0, 18)],
         cam=("orbit", (0, 7, 4.6), 8.0, -40, 50, 0, 28), sfx=[(0.1, "sparkle", 0.9), (0.4, "ding", 0.7), (0.8, "aww", 0.6)]),
]

direct(V, SPEC, suburb, cast)
