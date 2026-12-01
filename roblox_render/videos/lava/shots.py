"""lava / "The floor is lava, every kid knows it..." — Kai (10), a living room, grandma on the wardrobe, something under the couch.
Shots keyed to script word indices (audio/words.json), built with rbx.kit2.direct."""
from shotkit import *
from rbx import story
from rbx.story import *
from rbx.kit2 import *
import math, random
from mathutils import Vector
from rbx.core import _MATS

V = Video(__file__)
story.bind(V)

SOFA = (-12.0, 4.0)
SOFA_TOP = 4.5
TABLE = (2.0, 0.0)
TABLE_TOP = 3.5
SHELF = (13.0, 6.0)
SHELF_TOP = 8.4
WARD = (15.0, 17.0)
WARD_TOP = 13.4


# ================================================================== materials
def lava_mat():
    if "lava" in _MATS:
        return _MATS["lava"]
    m = D.materials.new("lava")
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = next(n for n in N if n.type == "BSDF_PRINCIPLED")
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    mp.name = "LavaMap"
    mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    L.new(tc.outputs["Object"], mp.inputs[0])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.0
    nz.inputs["Detail"].default_value = 5.0
    nz.inputs["Distortion"].default_value = 1.2
    L.new(mp.outputs[0], nz.inputs[0])
    cr = N.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].position = 0.35
    els[0].color = (0.18, 0.015, 0.0, 1)
    els[1].position = 0.7
    els[1].color = (1.0, 0.55, 0.05, 1)
    mid = els.new(0.55)
    mid.color = (0.9, 0.18, 0.02, 1)
    L.new(nz.outputs["Fac"], cr.inputs[0])
    L.new(cr.outputs[0], b.inputs["Base Color"])
    L.new(cr.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 2.6
    b.inputs["Roughness"].default_value = 0.4
    _MATS["lava"] = m
    return m


def lava_flow(t0, t1, speed=2.0):
    try:
        mp = _MATS["lava"].node_tree.nodes["LavaMap"]
        mp.inputs["Location"].default_value = (0, 0, 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=F(t0))
        mp.inputs["Location"].default_value = (speed * (t1 - t0), speed * 0.5 * (t1 - t0), 0.8 * speed * (t1 - t0))
        mp.inputs["Location"].keyframe_insert("default_value", frame=F(t1))
    except Exception as e:
        print("lava_flow", e)


# ================================================================== set
def living_room(t0, t1, lava=True, night=False, under=0.0, fingers=False):
    o = type("O", (), {})()
    if lava:
        world((0.05, 0.025, 0.02), 0.4)
        plane("floor", 120, 120, (0, 0, 0), lava_mat())
        lava_flow(t0, t1 + 1.0)
        light("lavalight", "AREA", (0, 4, 0.6), 34000, (1.0, 0.42, 0.1), 60, rot=(180, 0, 0))
        light("key", "AREA", (0, -24, 20), 22000, (1.0, 0.8, 0.6), 24, target=(0, 4, 4))
    elif night:
        world((0.015, 0.02, 0.05), 0.4)
        plane("floor", 120, 120, (0, 0, 0), flesh("carpet", "#7a6a58", "#5e5042", scale=2.2, rough=0.95, bump=0.25, emit=0.0))
        light("moon", "AREA", (-10, -22, 26), 26000, (0.55, 0.65, 1.0), 26, target=(0, 4, 4))
        light("lamp", "POINT", (14, 14, 12), 1800, (1.0, 0.72, 0.4), 1.0)
    else:
        world((0.2, 0.18, 0.2), 0.5)
        plane("floor", 120, 120, (0, 0, 0), flesh("carpet", "#b8a890", "#9a8a72", scale=2.2, rough=0.95, bump=0.25, emit=0.0))
        light("key", "AREA", (0, -24, 20), 32000, (1.0, 0.92, 0.8), 24, target=(0, 4, 4))
        light("fill", "AREA", (-20, -10, 12), 9000, (0.8, 0.88, 1.0), 20, target=(0, 4, 4))
    # walls
    Mw = M("#b8a37e", 0.9)
    box("wback", (80, 0.6, 34), (0, 26, 17), Mw, 0)
    box("wleft", (0.6, 80, 34), (-28, 0, 17), Mw, 0)
    box("wright", (0.6, 80, 34), (28, 0, 17), Mw, 0)
    # sofa on short legs, dark gap underneath
    sx, sy = SOFA
    Ms = M("#3f6f9a", 0.85)
    box("sofa_base", (14, 6, 2.2), (sx, sy, 2.6), Ms, 0.35)
    box("sofa_back", (14, 1.6, 4.4), (sx, sy + 2.6, 5.0), Ms, 0.35)
    for s_ in (-1, 1):
        box(f"sofa_arm{s_}", (1.8, 6, 3.4), (sx + s_ * 6.4, sy, 4.2), Ms, 0.35)
    for k in range(3):
        box(f"sofa_cu{k}", (3.9, 4.6, 0.9), (sx - 4.4 + k * 4.4, sy - 0.2, 4.0), M("#4f82b0", 0.9), 0.3)
    for s_ in (-1, 1):
        for t_ in (-1, 1):
            cyl(f"sofa_leg{s_}{t_}", 0.4, 1.5, (sx + s_ * 6.5, sy + t_ * 2.4, 0.75), M("#2a1a10", 0.6), verts=8)
    box("sofa_dark", (13, 5.2, 1.4), (sx, sy, 0.7), M("#020202", 1.0), 0.0)
    # coffee table
    tx, ty = TABLE
    box("tab_top", (9, 5, 0.6), (tx, ty, TABLE_TOP - 0.3), M("#8a5a32", 0.6), 0.1)
    for s_ in (-1, 1):
        for t_ in (-1, 1):
            cyl(f"tab_leg{s_}{t_}", 0.35, TABLE_TOP - 0.6, (tx + s_ * 3.9, ty + t_ * 2.0, (TABLE_TOP - 0.6) / 2), M("#6a4222", 0.6), verts=8)
    # bookcase
    bx, by = SHELF
    Mb = M("#7a5232", 0.7)
    box("book_body", (6, 2.4, SHELF_TOP), (bx, by, SHELF_TOP / 2), Mb, 0.08)
    for k in range(4):
        box(f"book_sh{k}", (5.6, 2.6, 0.3), (bx, by - 0.1, 1.6 + k * 1.8), Mb, 0.03)
        for j in range(5):
            box(f"bk{k}{j}", (0.45, 1.8, 1.2), (bx - 2.2 + j * 0.9, by - 0.4, 2.4 + k * 1.8), M(["#c8423a", "#3a7fc8", "#f2c14e", "#4a9a5a", "#8a5ac8"][j], 0.8), 0.04)
    # wardrobe with grandma's nest on top
    wx, wy = WARD
    box("ward_body", (7.5, 4.4, WARD_TOP), (wx, wy, WARD_TOP / 2), M("#5a3a24", 0.7), 0.1)
    for s_ in (-1, 1):
        box(f"ward_door{s_}", (3.4, 0.2, WARD_TOP - 1.0), (wx + s_ * 1.8, wy - 2.25, WARD_TOP / 2), M("#6a4630", 0.6), 0.04)
        sphere(f"ward_knob{s_}", 0.22, (wx + s_ * 0.5, wy - 2.4, 6.6), M("#e2b23a", 0.3, metal=0.9), seg=8)
    box("nest", (5, 3, 0.6), (wx, wy, WARD_TOP + 0.3), M("#c8506a", 0.9), 0.25)
    box("nest_pil", (2, 1.4, 0.7), (wx - 1.4, wy + 0.8, WARD_TOP + 0.8), M("#f4e8d0", 0.9), 0.3)
    # tv + lamp
    box("tv", (9, 0.8, 5.2), (-2, 24.8, 5.5), M("#101014", 0.3), 0.1)
    box("tv_stand", (11, 3, 2.8), (-2, 24, 1.4), M("#4a3a2a", 0.7), 0.05)
    cyl("lamp_p", 0.25, 9, (-22, 14, 4.5), M("#2a2a2a", 0.4, metal=0.8), verts=8)
    sphere("lamp_s", 1.6, (-22, 14, 9.6), emitm("#ffcf8a", 3.0 if not lava else 1.0), (1, 1, 0.8), seg=14)
    if under > 0:
        for s_ in (-1, 1):
            sphere(f"eye{s_}", 0.32, (sx + s_ * 0.8, sy - 1.6, 0.7), emitm("#e8f4ff", 6.0 * under), seg=10)
    return o


def h_shoe_fall(x, y, z0, t0, t1, end=0.5):
    sh = box("shoe", (1.0, 2.2, 0.9), (x, y, z0), M("#f4f4f4", 0.5), 0.2)
    sole = box("shoe_sole", (1.04, 2.24, 0.25), (0, 0, -0.4), M("#d8423a", 0.6), 0.05, parent=sh)
    sh.keyframe_insert("location", frame=F(t0))
    sh.keyframe_insert("rotation_euler", frame=F(t0))
    sh.location = (x + 0.4, y - 1.2, end)
    sh.rotation_euler = (math.radians(200), math.radians(40), math.radians(30))
    sh.keyframe_insert("location", frame=F(t1))
    sh.keyframe_insert("rotation_euler", frame=F(t1))
    return sh


def hf_shoe(x, y, z0, dt0, dt1):
    def f(ctx):
        h_shoe_fall(x, y, z0, ctx["t0"] + dt0, ctx["t0"] + dt1)
    return f


def hf_fingers(ctx):
    t0, t1 = ctx["t0"], ctx["t1"]
    sx, sy = SOFA
    Mp = M("#e8e0e0", 0.5)
    sh = box("shoe2", (1.0, 2.2, 0.9), (sx - 3.0, sy - 5.0, 0.5), M("#f4f4f4", 0.5), 0.2)
    sh.keyframe_insert("location", frame=F(t0 + 0.7))
    sh.location = (sx - 3.0, sy - 0.6, 0.5)
    sh.keyframe_insert("location", frame=F(t1))
    for k in range(2):
        f = cyl(f"finger{k}", 0.22, 3.4, (sx - 3.4 + k * 0.7, sy - 1.2, 0.55), Mp, verts=10, rot=(90, 0, 0))
        f.keyframe_insert("location", frame=F(t0))
        f.location = (sx - 3.4 + k * 0.7, sy - 2.4, 0.55)
        f.keyframe_insert("location", frame=F(t0 + 0.6))
        f.location = (sx - 3.4 + k * 0.7, sy + 0.3, 0.55)
        f.keyframe_insert("location", frame=F(t1))


def hf_hand(ctx):
    sx, sy = SOFA
    Mp = M("#e8e0e0", 0.5)
    root = empty("palehand", (sx + 1.0, sy - 3.4, 0.6))
    box("ph_palm", (1.5, 1.6, 0.5), (0, 0, 0), Mp, 0.2, parent=root)
    for k in range(4):
        cyl(f"ph_f{k}", 0.2, 1.8, (-0.55 + k * 0.37, -1.4, 0), Mp, verts=8, rot=(90, 0, 0), parent=root)
    root.keyframe_insert("location", frame=F(ctx["t0"]))
    root.location = (sx + 1.0, sy - 8.6, 0.8)
    root.keyframe_insert("location", frame=F(ctx["t1"]))


# ================================================================== cast
def f_grandma(t0, t1, expr="neutral", loc=(0, 0, 0), rot=0.0):
    g = story.grandma(t0, t1, expr)
    g.pose(t0, loc=loc, rot=rot)
    return g


cast = dict(
    kai=mkcast("Kai", skin="#e8c39e", shirt="#3a8fd8", pants="#4a4a55", hair="spiky", hair_color="#2a1d16", face="kid",
               vneck="#8fc8f0", scale=0.92),
    mom=mkcast("Mom", skin="#f1dfc6", shirt="#d86a4a", pants="#3a3a4a", hair="bob", hair_color="#5a2e1c", face="girl", sleeves="long"),
    grandma=f_grandma,
    mia=mkcast("Mia", skin="#f1dfc6", shirt="#f09ac2", pants="#f6c0d8", hair="bun", hair_color="#c87a3a", face="girl", scale=0.7),
    k1=mkcast("K1", skin="#d9b48f", shirt="#63c06a", pants="#2f3f6a", hair="messy", hair_color="#1d1714", face="kid", scale=0.85),
    k2=mkcast("K2", skin="#a8714a", shirt="#e8b520", pants="#3a3a4a", hair="short", hair_color="#1d1714", face="kid", scale=0.8),
)

KAI_S = (SOFA[0], SOFA[1] - 0.4, SOFA_TOP)
KAI_T = (TABLE[0], TABLE[1], TABLE_TOP)
KAI_H = (SHELF[0], SHELF[1] - 0.4, SHELF_TOP)
GM = (WARD[0], WARD[1] - 0.2, WARD_TOP - 1.9 + 0.5)


def sit_pose(**kw):
    d = dict(legL=(85, 3), legR=(85, -3), armL=(25, 6), armR=(25, 6))
    d.update(kw)
    return ("pose", 0, d)


def leap(p0, p1, h=3.0):
    return [("jump_to", p0, p1, h)]


# ================================================================== the shots
SPEC = [
    # 1 HOOK
    dict(w=0, d="HOOK: Kai leaps off the sofa arm over glowing lava, camera swoops",
         set=dict(lava=True), chars=[("kai", "scream", (SOFA[0] + 6.4, SOFA[1], 5.9), 90, [("jump", 0.1, 3.0, 0.7)])],
         cam=("move", (-4, -10, 1.6), (-16, -14, 9), (-9, 3, 4), (-8, 4, 6), 26, dict(fstop=7.0)),
         crash=(0.3, 26, 16, 0.3), shake=0.5, sfx=[(0, "whoosh", 0.9), (0.15, "sizzle", 0.8), (0.4, "rumble", 0.6)]),
    # 2 every kid knows it.
    dict(w=4, d="every kid knows it: three kids on the sofa, all pointing at the floor",
         set=dict(lava=True),
         chars=[("kai", "smug", KAI_S, 0, [("act", "point", 0.2)]),
                ("k1", "worried", (SOFA[0] - 3.8, SOFA[1] - 0.4, SOFA_TOP), 10, [("act", "point_l", 0.3)]),
                ("k2", "worried", (SOFA[0] + 3.8, SOFA[1] - 0.4, SOFA_TOP), -10, [("act", "point", 0.4)])],
         cam=("push", (SOFA[0], SOFA[1], 8.0), 14.0, 8.0, 12, 8, 26, dict(yaw1=-10)),
         sfx=[(0.2, "sizzle", 0.6), (0.5, "crowd", 0.3)]),
    # 3 For a hundred years,
    dict(w=8, d="For a hundred years: wide pull-back across the glowing room, 100 pops",
         set=dict(lava=True), chars=[], fx=[("text", "100 YEARS", (0, 2, 13), 0.5, 3.0, "#ffd070")],
         cam=("move", (0, -12, 4), (0, -32, 14), (0, 8, 5), (0, 8, 7), 22, dict(fstop=9.0)), sfx=[(0, "rumble", 0.7), (0.5, "boom", 0.5)]),
    # 4 we've lived on furniture,
    dict(w=12, d="we've lived on furniture: sweep over families living on the sofa, table, shelf",
         set=dict(lava=True),
         chars=[("mom", "happy", (TABLE[0], TABLE[1], TABLE_TOP), 0, [("act", "wave", 0.2)]),
                ("k1", "smile", (SHELF[0], SHELF[1] - 0.4, SHELF_TOP), -20, [])],
         cam=("move", (-20, -14, 6), (14, -16, 10), (-10, 4, 5), (8, 4, 6), 24, dict(fstop=6.0)),
         sfx=[(0.1, "whoosh", 0.5), (0.5, "crowd", 0.4)]),
    # 5 jumping from sofa
    dict(w=16, d="jumping from sofa: Kai coils on the sofa arm",
         set=dict(lava=True), chars=[("kai", "determined", (SOFA[0] + 6.4, SOFA[1], 5.9), 90, [("act", "brace", 0.0)])],
         cam=("push", (SOFA[0] + 6.4, SOFA[1], 7.0), 9.0, 5.5, -50, 4, 30, dict(yaw1=-30)), sfx=[(0.1, "click", 0.4)]),
    # 6 to table
    dict(w=19, d="to table: mid-air leap from sofa to table, camera tracks sideways",
         set=dict(lava=True), chars=[("kai", "joy", (SOFA[0] + 6.4, SOFA[1], 5.9), 90, [("jump", 0.0, 3.2, 0.7), ("pose", 0.0, dict(loc=(SOFA[0] + 6.4, SOFA[1], 5.9))),
                                                                                      ("pose", 0.7, dict(loc=(TABLE[0] - 4, TABLE[1], TABLE_TOP)))])],
         cam=("move", (-6, -12, 6), (0, -12, 6), (-6, 2, 6), (2, 1, 5.5), 28, dict(fstop=5.0)), sfx=[(0.0, "whoosh", 0.8), (0.65, "thud", 0.6)]),
    # 7 to shelf.
    dict(w=21, d="to shelf: big leap table to shelf, low angle, lava glowing under him",
         set=dict(lava=True), chars=[("kai", "scream", (TABLE[0] + 4, TABLE[1], TABLE_TOP), 90, [("jump", 0.0, 4.2, 0.9),
                                                                                              ("pose", 0.0, dict(loc=(TABLE[0] + 4, TABLE[1], TABLE_TOP))),
                                                                                              ("pose", 1.0, dict(loc=(SHELF[0] - 3.4, SHELF[1], SHELF_TOP)))])],
         cam=("move", (4, -6, 0.8), (10, -8, 2.0), (8, 2, 6), (10, 4, 8.6), 24, dict(fstop=5.0)),
         crash=(0.4, 24, 16, 0.2), shake=0.4, sfx=[(0.0, "whoosh", 0.9), (0.4, "sizzle", 0.8), (0.95, "thud", 0.7)]),
    # 8 Mom says one wrong step
    dict(w=23, d="Mom says one wrong step: Mom wags a finger, serious",
         set=dict(lava=True), chars=[("mom", "worried", (TABLE[0], TABLE[1], TABLE_TOP), 0, [("talk",), ("act", "point", 0.2)])],
         cam=("push", (TABLE[0], TABLE[1], TABLE_TOP + 4.6), 9.0, 5.4, -14, 2, 32, dict(yaw1=10)), sfx=[(0.2, "whoosh", 0.3)]),
    # 9 and you melt.
    dict(w=28, d="and you melt: a toy soldier dips and melts in the lava, bubbles",
         set=dict(lava=True), chars=[],
         hook=lambda c: [bubbles("lb", ((-4, 4), (-2, 2)), 0.1, c["t0"], c["t1"], 12, seed=3),
                         steam("ls", (0, 0, 0.3), c["t0"] + 0.4, 8, 2, 1.8)],
         cam=("move", (2, -6, 1.2), (1, -3.6, 1.0), (0, 0, 0.4), (0, 0, 0.3), 36, dict(fstop=2.4)),
         crash=(0.3, 36, 26, 0.2), sfx=[(0.1, "sizzle", 1.0), (0.2, "bubble", 0.9), (0.9, "squelch", 0.7)]),
    # 10 I'm Kai,
    dict(w=31, d="I'm Kai: hero orbit on the sofa arm",
         set=dict(lava=True), chars=[("kai", "smile", KAI_S, 0, [("act", "wave", 0.0), ("talk",)])],
         cam=("orbit", (SOFA[0], SOFA[1] - 0.4, SOFA_TOP + 3.6), 8.5, -28, 24, -8, 26), sfx=[(0, "whoosh", 0.5), (0.3, "sparkle", 0.4)]),
    # 11 I'm Ten,
    dict(w=33, d="I'm Ten: arms up, 10 pops",
         set=dict(lava=True), chars=[("kai", "happy", KAI_S, 0, [("act", "cheer", 0.0), ("talk",)])],
         fx=[("text", "10", (SOFA[0] + 2.6, SOFA[1] - 2.4, 10.4), 0.35, 3.0, "#ffe14a"), ("sparkle", (SOFA[0] + 2.6, SOFA[1] - 2.5, 10.6), 0.35, 1.2, 10)],
         cam=("push", (SOFA[0], SOFA[1] - 0.4, SOFA_TOP + 4.4), 10.0, 6.6, 8, -4, 28, dict(yaw1=-10)), crash=(0.35, 28, 20, 0.14),
         sfx=[(0.35, "pop", 0.8), (0.35, "ding", 0.6)]),
    # 12 and I'm the best
    dict(w=35, d="and I'm the best: Kai on the table, fists on hips, cocky",
         set=dict(lava=True), chars=[("kai", "smug", KAI_T, 0, [("act", "cross", 0.0), ("talk",)])],
         cam=("push", (TABLE[0], TABLE[1], TABLE_TOP + 4.4), 8.5, 5.6, 20, -6, 28, dict(yaw1=-14)), sfx=[(0.2, "whoosh", 0.4)]),
    # 13 jumper in the house.
    dict(w=39, d="jumper in the house: Kai flips from shelf to sofa, camera whirls",
         set=dict(lava=True), chars=[("kai", "joy", (SHELF[0] - 3.4, SHELF[1], SHELF_TOP), 90, [("jump", 0.0, 4.5, 1.0)])],
         cam=("orbit", (6, 4, 9), 14.0, -40, 80, 6, 24), crash=(0.5, 24, 17, 0.2), shake=0.4,
         sfx=[(0.0, "whoosh", 0.9), (0.5, "sparkle", 0.6), (0.9, "thud", 0.6)]),
    # 14 Grandma lives alone
    dict(w=43, d="Grandma lives alone: wardrobe reveal, a tiny figure on top, tilt up",
         set=dict(lava=True), chars=[("grandma", "worried", GM, 0, [sit_pose()])],
         cam=("move", (10, -8, 2), (12, -10, 8), (WARD[0], WARD[1], 4), (WARD[0], WARD[1], 14), 22, dict(fstop=7.0)),
         sfx=[(0.1, "wind", 0.5), (0.5, "creak", 0.5)]),
    # 15 on top of the wardrobe.
    dict(w=46, d="on top of the wardrobe: Grandma in her nest, blanket, glasses glint, orbit",
         set=dict(lava=True), chars=[("grandma", "neutral", GM, 0, [sit_pose(head=(0, 6, 0)), ("talk",)])],
         cam=("orbit", (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.2), 9.0, -30, 22, -6, 28), sfx=[(0.1, "wind", 0.4)]),
    # 16 She never comes down.
    dict(w=51, d="She never comes down: Grandma looks down at the lava, Kai looks up, cut-in",
         set=dict(lava=True), chars=[("grandma", "worried", GM, 0, [sit_pose(head=(0, 22, 0))]),
                                     ("kai", "lookup", (WARD[0] - 6, WARD[1] - 6, 0.0), 0, [])],
         cam=("move", (8, 2, 6), (12, 4, 11), (WARD[0] - 3, WARD[1] - 6, 6), (WARD[0], WARD[1] - 2, 13), 24, dict(fstop=6.0)),
         sfx=[(0.3, "wind", 0.5), (0.7, "creak", 0.5)]),
    # 17 Yesterday,
    dict(w=55, d="Yesterday: warm afternoon, Kai balances on the sofa arm, wobble",
         set=dict(lava=True), chars=[("kai", "smile", (SOFA[0] + 6.4, SOFA[1], 5.9), 0, [("pose", 0.0, dict(armL=(10, 40), armR=(10, 40))), ("pose", 0.4, dict(armL=(10, 60), armR=(10, 30), torso=(0, -2, 8)))])],
         cam=("orbit", (SOFA[0] + 6.4, SOFA[1], 8.8), 8.0, 20, -30, -4, 28), sfx=[(0.2, "creak", 0.4)]),
    # 18 I slipped
    dict(w=56, d="I slipped and: slow-mo slip, arms windmilling over the lava",
         set=dict(lava=True), chars=[("kai", "terror", (SOFA[0] + 6.4, SOFA[1], 5.9), 0,
                                      [("pose", 0.0, dict(armL=(120, 40), armR=(150, 30), torso=(0, -14, 12), legL=(20, 6))),
                                       ("pose", 0.5, dict(loc=(SOFA[0] + 7.6, SOFA[1] - 2.4, 5.0), armL=(160, 20), armR=(160, 40), torso=(0, -24, 0)))])],
         cam=("move", (-2, -10, 5), (-2, -9, 6), (SOFA[0] + 6.8, SOFA[1] - 1, 6), (SOFA[0] + 7.4, SOFA[1] - 2, 5), 30, dict(fstop=3.0)),
         crash=(0.2, 30, 20, 0.2), sfx=[(0.1, "gasp", 0.7), (0.3, "squeak", 0.6)]),
    # 19 my shoe fell off.
    dict(w=59, d="my shoe fell off: the shoe tumbles toward the lava, camera follows it down",
         set=dict(lava=True), chars=[("kai", "scream", (SOFA[0] + 6.8, SOFA[1] - 1.4, 5.4), 0, [("pose", 0.0, dict(armL=(150, 30), armR=(150, 30)))])],
         hook=hf_shoe(SOFA[0] + 6.8, SOFA[1] - 1.4, 5.2, 0.0, 0.7),
         cam=("move", (SOFA[0] + 2, -8, 6), (SOFA[0] + 4, -8, 1.0), (SOFA[0] + 6.8, SOFA[1] - 1.4, 5), (SOFA[0] + 7.2, SOFA[1] - 2.6, 0.5), 28, dict(fstop=4.0)),
         sfx=[(0.1, "whoosh", 0.6), (0.2, "gasp", 0.5)]),
    # 20 I waited for the
    dict(w=63, d="I waited for the: Kai clenches, eyes shut, cringe, trembling",
         set=dict(lava=True), chars=[("kai", "scared", (SOFA[0] + 6.8, SOFA[1] - 1.4, 5.4), 0,
                                     [("pose", 0.0, dict(armL=(140, -25), armR=(140, -25), torso=(0, 10, 0))), ("face", 0.0, "yawn"), ("tremble", 0.7)])],
         cam=("push", (SOFA[0] + 6.8, SOFA[1] - 1.4, 8.8), 8.0, 4.6, 8, 2, 40, dict(fstop=2.0)), sfx=[(0.1, "heartbeat", 0.9)]),
    # 21 hiss and the smoke.
    dict(w=67, d="hiss and the smoke: lava bubbles, steam, we wait for the sizzle that never comes",
         set=dict(lava=True), chars=[],
         hook=lambda c: [steam("hs", (SOFA[0] + 7.4, SOFA[1] - 2.6, 0.4), c["t0"] + 0.1, 8, 4, 2.0),
                         bubbles("hb", ((SOFA[0] + 5, SOFA[0] + 10), (SOFA[1] - 5, SOFA[1] - 1)), 0.1, c["t0"], c["t1"], 10, seed=5)],
         cam=("move", (SOFA[0] + 4, -8, 2.0), (SOFA[0] + 6.4, -5, 1.2), (SOFA[0] + 7.4, SOFA[1] - 2.6, 0.5), (SOFA[0] + 7.4, SOFA[1] - 2.6, 0.5), 34, dict(fstop=2.6)),
         sfx=[(0.1, "sizzle", 0.9), (0.4, "bubble", 0.8), (1.0, "hiss", 0.8)]),
    # 22 Instead,
    dict(w=71, d="Instead: dead quiet, Kai opens one eye",
         set=dict(lava=True), chars=[("kai", "scared", (SOFA[0] + 6.8, SOFA[1] - 1.4, 5.4), 0, [("pose", 0.0, dict(armL=(140, -25), armR=(140, -25))), ("face", 0.5, "sus")])],
         cam=("push", (SOFA[0] + 6.8, SOFA[1] - 1.4, 8.9), 6.0, 3.8, 0, 2, 50, dict(fstop=1.8)), hand=0.2, sfx=[(0.3, "click", 0.4)]),
    # 23 I heard a soft
    dict(w=72, d="I heard a soft: sneak toward the floor, ear first",
         set=dict(lava=True), chars=[("kai", "confused", (SOFA[0] + 6.8, SOFA[1] - 1.4, 5.4), 0, [("pose", 0.0, dict(head=(0, 16, 14)))])],
         cam=("move", (SOFA[0] + 2, -6, 3.0), (SOFA[0] + 5.4, -4, 2.0), (SOFA[0] + 6.8, SOFA[1] - 1.4, 5), (SOFA[0] + 7.4, SOFA[1] - 2.6, 0.5), 30, dict(fstop=3.0)),
         sfx=[(0.3, "heartbeat", 0.7)]),
    # 24 thud.
    dict(w=76, d="thud: the shoe lands on CARPET, the lava is gone, a soft puff of dust",
         set=dict(lava=False), chars=[],
         hook=lambda c: [h_shoe_fall(SOFA[0] + 7.4, SOFA[1] - 2.6, 4.0, c["t0"], c["t0"] + 0.25, 0.5),
                         steam("dust", (SOFA[0] + 7.6, SOFA[1] - 3.2, 0.5), c["t0"] + 0.25, 5, 8, 0.8)],
         cam=("move", (SOFA[0] + 5, -6, 4), (SOFA[0] + 7, -4.6, 1.0), (SOFA[0] + 7.4, SOFA[1] - 2.6, 3), (SOFA[0] + 7.6, SOFA[1] - 3.0, 0.5), 30, dict(fstop=3.0)),
         crash=(0.25, 30, 20, 0.2), sfx=[(0.25, "thud", 1.0), (0.3, "pop", 0.4)]),
    # 25 The shoe lay on the
    dict(w=77, d="The shoe lay on the: close on the shoe on a calm carpet",
         set=dict(lava=False), chars=[],
         hook=lambda c: [h_shoe_fall(SOFA[0] + 7.6, SOFA[1] - 3.0, 0.5, c["t0"], c["t0"] + 0.05, 0.5)],
         cam=("move", (SOFA[0] + 4, -6, 1.2), (SOFA[0] + 8, -5.6, 1.4), (SOFA[0] + 7.6, SOFA[1] - 3.0, 0.5), (SOFA[0] + 7.6, SOFA[1] - 3.0, 0.5), 34, dict(fstop=2.4)),
         sfx=[(0.2, "wind", 0.3)]),
    # 26 carpet,
    dict(w=82, d="carpet: macro of carpet fibres, sliding",
         set=dict(lava=False), chars=[],
         cam=("move", (-6, -4, 0.6), (6, -4, 0.8), (-2, 2, 0.1), (4, 2, 0.1), 40, dict(fstop=2.2)), sfx=[(0.1, "rise", 0.3)]),
    # 27 perfectly fine.
    dict(w=83, d="perfectly fine: wide, ordinary carpet, Kai stunned on the sofa arm",
         set=dict(lava=False), chars=[("kai", "gasp", (SOFA[0] + 6.8, SOFA[1] - 1.4, 5.4), 0, [("act", "hands_head", 0.3)])],
         cam=("move", (-4, -20, 8), (-2, -26, 12), (SOFA[0] + 4, 4, 5), (SOFA[0] + 4, 4, 5), 22, dict(fstop=8.0)),
         crash=(0.4, 22, 16, 0.25), sfx=[(0.2, "gasp", 0.6), (0.5, "ding", 0.5)]),
    # 28 That night,
    dict(w=85, d="That night: moonlit room, sleeping furniture families",
         set=dict(lava=False, night=True), chars=[("k1", "sleepy", (SOFA[0] - 3, SOFA[1] - 0.4, SOFA_TOP - 1.2), 0, [sit_pose()])],
         cam=("move", (-18, -16, 6), (-6, -20, 8), (-8, 4, 4), (-4, 4, 4), 24, dict(fstop=6.0)),
         sfx=[(0, "crickets", 0.6), (0.4, "wind", 0.4)]),
    # 29 I climbed up to grandma.
    dict(w=87, d="I climbed up to grandma: Kai scrambles up the bookcase toward the wardrobe",
         set=dict(lava=False, night=True), chars=[("kai", "determined", (SHELF[0] - 3.8, SHELF[1] - 1.4, 1.0), 90, [("pose", 0.0, dict(armL=(160, 20), armR=(100, 20))),
                                                                                                                   ("pose", 0.6, dict(loc=(SHELF[0] - 3.8, SHELF[1] - 1.4, 5.0), armL=(100, 20), armR=(160, 20))),
                                                                                                                   ("pose", 1.3, dict(loc=(SHELF[0] - 3.8, SHELF[1] - 1.4, 8.4), armL=(160, 20), armR=(100, 20)))])],
         cam=("move", (-2, -10, 2), (4, -9, 10), (SHELF[0] - 3, SHELF[1], 3), (SHELF[0] - 2, SHELF[1], 9), 24, dict(fstop=6.0)),
         sfx=[(0.1, "footsteps", 0.5), (0.5, "creak", 0.6), (1.1, "grunt", 0.4)]),
    # 30 The floor isn't lava,
    dict(w=92, d="The floor isn't lava: Kai faces Grandma at the top, whisper tension",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose()]),
                                                  ("kai", "worried", (WARD[0] - 4.4, WARD[1] - 4.0, WARD_TOP - 0.2), -30, [("talk",)])],
         cam=("push", (WARD[0] - 2, WARD[1] - 2.0, WARD_TOP + 3.0), 9.0, 6.0, -10, 2, 30, dict(yaw1=14)), sfx=[(0.2, "whisper", 0.5), (0.5, "wind", 0.4)]),
    # 31 I said.
    dict(w=96, d="I said: Kai's brave face, then waiting",
         set=dict(lava=False, night=True), chars=[("kai", "determined", (WARD[0] - 3.4, WARD[1] - 3.4, WARD_TOP - 0.2), -20, [("talk",)])],
         cam=("push", (WARD[0] - 3.4, WARD[1] - 3.4, WARD_TOP + 3.8), 7.0, 4.6, -8, 2, 36, dict(yaw1=10)), sfx=[(0.4, "heartbeat", 0.7)]),
    # 32 She stared at me.
    dict(w=98, d="She stared at me: Grandma stares, slow creeping push-in, unblinking",
         set=dict(lava=False, night=True), chars=[("grandma", "sus", GM, 0, [sit_pose(head=(0, 8, 0))])],
         cam=("push", (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.6), 9.0, 4.2, 0, 0, 40, dict(fstop=2.0)), hand=0.15,
         sfx=[(0.2, "heartbeat", 0.9), (0.8, "creak", 0.4)]),
    # 33 No,
    dict(w=102, d="No: Grandma's mouth, one word",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose(), ("talk",)])],
         cam=("push", (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.6), 6.0, 3.6, 8, 0, 50, dict(fstop=1.8)), crash=(0.05, 50, 62, 0.3), sfx=[(0.1, "whisper", 0.7)]),
    # 34 she whispered.
    dict(w=103, d="she whispered: over Kai's shoulder to Grandma, whisper close",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose(), ("talk",)]),
                                                  ("kai", "scared", (WARD[0] - 3.0, WARD[1] - 3.6, WARD_TOP - 0.2), -20, [])],
         cam=("move", (WARD[0] - 6, WARD[1] - 8, WARD_TOP + 2.6), (WARD[0] - 4, WARD[1] - 6.4, WARD_TOP + 2.2), (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.6), (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.6), 42, dict(fstop=2.0)),
         sfx=[(0.1, "whisper", 0.9), (0.8, "heartbeat", 0.7)]),
    # 35 It stopped being lava
    dict(w=105, d="It stopped being lava: the room, as grandma remembers - lava glow fades from orange to carpet",
         set=dict(lava=True), chars=[],
         cam=("move", (0, -26, 10), (0, -20, 5), (0, 8, 5), (0, 8, 3), 22, dict(fstop=9.0)),
         sfx=[(0.1, "sizzle", 0.7), (0.8, "rise", 0.5)]),
    # 36 80 years ago.
    dict(w=109, d="80 years ago: huge 80, a calendar-spin crash zoom on grandma",
         set=dict(lava=False, night=True), chars=[("grandma", "sleepy", GM, 0, [sit_pose(), ("talk",)])],
         fx=[("text", "80 YEARS", (WARD[0] - 7, WARD[1] - 7, WARD_TOP + 5.6), 0.2, 2.6, "#ffffff")],
         cam=("push", (WARD[0], WARD[1] - 0.2, WARD_TOP + 2.0), 12.0, 7.0, -30, 4, 26, dict(yaw1=10)), crash=(0.2, 26, 16, 0.25),
         sfx=[(0.2, "boom", 0.7), (0.4, "ding", 0.4)]),
    # 37 Then why do we jump?
    dict(w=112, d="Then why do we jump: Kai throws up his arms, asks the room",
         set=dict(lava=False, night=True), chars=[("kai", "confused", (WARD[0] - 3.4, WARD[1] - 3.4, WARD_TOP - 0.2), -20, [("act", "shrug", 0.0), ("talk",)])],
         cam=("orbit", (WARD[0] - 3.4, WARD[1] - 3.4, WARD_TOP + 3.8), 8.0, -30, 20, 0, 30), sfx=[(0.3, "whoosh", 0.4)]),
    # 38 Because lava was the
    dict(w=117, d="Because lava was the: Grandma leans forward, secret",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose(torso=(0, 16, 0)), ("talk",)])],
         cam=("push", (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.6), 8.0, 5.0, 14, -4, 32, dict(yaw1=-10)), sfx=[(0.2, "whisper", 0.6)]),
    # 39 only story that
    dict(w=121, d="only story that: Grandma, eyes on Kai, cold light",
         set=dict(lava=False, night=True), chars=[("grandma", "sus", GM, 0, [sit_pose(torso=(0, 16, 0)), ("talk",)])],
         cam=("orbit", (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.4), 6.5, 24, -14, 0, 36), sfx=[(0.3, "wind", 0.4)]),
    # 40 kept children off the floor.
    dict(w=124, d="kept children off the floor: wide, tiny kids frozen on their furniture, orbit",
         set=dict(lava=False, night=True),
         chars=[("k1", "scared", (SOFA[0] - 3, SOFA[1] - 0.4, SOFA_TOP), 0, []), ("k2", "scared", (TABLE[0], TABLE[1], TABLE_TOP), 0, []),
                ("mia", "worried", (SHELF[0], SHELF[1] - 0.4, SHELF_TOP), 0, [])],
         cam=("orbit", (0, 6, 5), 28.0, -30, 40, 8, 22), sfx=[(0.3, "wind", 0.5), (1.0, "creak", 0.5)]),
    # 41 Her hands shook.
    dict(w=129, d="Her hands shook: macro on Grandma's trembling hands",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose(armL=(70, 14), armR=(70, 14)), ("tremble", 2.0)])],
         cam=("move", (WARD[0] + 1, WARD[1] - 7, WARD_TOP + 0.6), (WARD[0] + 0.4, WARD[1] - 4.6, WARD_TOP + 0.4), (WARD[0], WARD[1] - 1, WARD_TOP - 0.2), (WARD[0], WARD[1] - 1, WARD_TOP - 0.2), 50, dict(fstop=1.8)),
         sfx=[(0.1, "shiver", 0.9)]),
    # 42 My sister stepped down
    dict(w=132, d="My sister stepped down: Mia, small, steps off the shelf toward the carpet",
         set=dict(lava=False, night=True), chars=[("mia", "happy", (SHELF[0] - 1, SHELF[1] - 0.4, SHELF_TOP), 0, [("pose", 0.0, dict(loc=(SHELF[0] - 1, SHELF[1] - 0.4, SHELF_TOP))), ("pose", 0.9, dict(loc=(SHELF[0] - 1, SHELF[1] - 4.4, 0.0)))])],
         cam=("move", (SHELF[0] - 6, -2, 8), (SHELF[0] - 6, -6, 4), (SHELF[0] - 1, SHELF[1] - 1, 7), (SHELF[0] - 1, SHELF[1] - 4, 2), 28, dict(fstop=4.0)),
         sfx=[(0.1, "footsteps", 0.5), (0.9, "thud", 0.4)]),
    # 43 when she was seven.
    dict(w=136, d="when she was seven: 7 pops over little Mia",
         set=dict(lava=False, night=True), chars=[("mia", "smile", (SHELF[0] - 1, SHELF[1] - 4.4, 0.0), 0, [("act", "wave", 0.0)])],
         fx=[("text", "7", (SHELF[0] - 1, SHELF[1] - 6.4, 6.6), 0.2, 3.2, "#ffe14a")],
         cam=("push", (SHELF[0] - 1, SHELF[1] - 4.4, 3.0), 10.0, 6.0, 6, 4, 28, dict(yaw1=-10)), sfx=[(0.2, "pop", 0.7)]),
    # 44 She wasn't burned,
    dict(w=140, d="She wasn't burned: Grandma shakes her head, hands open, carpet untouched",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose(), ("talk",), ("act", "shrug", 0.3)])],
         cam=("push", (WARD[0], WARD[1] - 0.2, WARD_TOP + 1.6), 8.0, 5.0, -14, 2, 32, dict(yaw1=12)), sfx=[(0.2, "whisper", 0.5)]),
    # 45 something took her.
    dict(w=143, d="something took her: the room goes dark, camera creeps down the wardrobe toward the floor",
         set=dict(lava=False, night=True, under=0.6), chars=[],
         cam=("move", (WARD[0] - 5, WARD[1] - 8, WARD_TOP), (WARD[0] - 10, WARD[1] - 14, 4), (WARD[0] - 3, WARD[1], WARD_TOP - 2), (SOFA[0] + 4, SOFA[1] - 4, 0.6), 24, dict(fstop=6.0)),
         shake=0.5, sfx=[(0.1, "growl", 0.9), (0.6, "heartbeat", 0.9)]),
    # 46 Took her where?
    dict(w=146, d="Took her where: Kai, scared, grips the wardrobe",
         set=dict(lava=False, night=True), chars=[("kai", "scared", (WARD[0] - 3.4, WARD[1] - 3.4, WARD_TOP - 0.2), -20, [("talk",), ("act", "brace", 0.0)])],
         cam=("push", (WARD[0] - 3.4, WARD[1] - 3.4, WARD_TOP + 3.8), 8.0, 4.4, -12, 2, 36, dict(yaw1=10)), crash=(0.3, 36, 50, 0.4), sfx=[(0.3, "heartbeat", 0.9)]),
    # 47 She pointed.
    dict(w=149, d="She pointed: Grandma's finger, the camera follows its line down",
         set=dict(lava=False, night=True), chars=[("grandma", "worried", GM, 0, [sit_pose(armR=(100, -4))])],
         cam=("move", (WARD[0] + 3, WARD[1] - 6, WARD_TOP + 1.0), (WARD[0] - 6, WARD[1] - 10, WARD_TOP - 4), (WARD[0] - 2, WARD[1] - 3, WARD_TOP - 1), (SOFA[0] + 4, SOFA[1] - 2, 0.6), 26, dict(fstop=5.0)),
         sfx=[(0.1, "whoosh", 0.5), (0.7, "creak", 0.6)]),
    # 48 Under the couch,
    dict(w=151, d="Under the couch: very low shot under the sofa edge, black and silent",
         set=dict(lava=False, night=True, under=0.0), chars=[],
         cam=("move", (SOFA[0] - 3, -8, 0.5), (SOFA[0] - 2, -4, 0.55), (SOFA[0], SOFA[1], 0.7), (SOFA[0], SOFA[1], 0.7), 28, dict(fstop=2.6)),
         sfx=[(0.1, "wind", 0.5), (0.5, "heartbeat", 0.8)]),
    # 49 my shoe was gone.
    dict(w=154, d="my shoe was gone: the spot where the shoe lay is empty carpet",
         set=dict(lava=False, night=True, under=0.5), chars=[],
         cam=("move", (SOFA[0] + 4, -3, 2.0), (SOFA[0] + 6.4, -1.6, 1.2), (SOFA[0] + 7.6, SOFA[1] - 3.0, 0.4), (SOFA[0] + 7.6, SOFA[1] - 3.0, 0.4), 30, dict(fstop=2.6)),
         crash=(0.8, 30, 22, 0.3), sfx=[(0.3, "heartbeat", 0.9), (0.9, "gasp", 0.4)]),
    # 50 Two pale fingers
    dict(w=158, d="Two pale fingers: pale fingers slide out from the dark under the couch",
         set=dict(lava=False, night=True), chars=[], hook=hf_fingers,
         cam=("move", (SOFA[0] - 3, -9, 1.6), (SOFA[0] - 3, -5.6, 1.0), (SOFA[0] - 3, SOFA[1] - 1, 0.6), (SOFA[0] - 3, SOFA[1] - 2, 0.55), 38, dict(fstop=2.2)),
         crash=(0.2, 38, 52, 0.3), sfx=[(0.1, "squelch", 0.8), (0.4, "scratch", 0.8)]),
    # 51 dragged it into the dark.
    dict(w=161, d="dragged it into the dark: the fingers drag the shoe under, camera shakes",
         set=dict(lava=False, night=True), chars=[], hook=hf_fingers,
         cam=("move", (SOFA[0] - 4, -8, 2.4), (SOFA[0] - 3.4, -5, 1.0), (SOFA[0] - 3, SOFA[1] - 2, 0.6), (SOFA[0] - 3, SOFA[1] - 0.6, 0.5), 32, dict(fstop=2.4)),
         shake=0.5, sfx=[(0.1, "scratch", 1.0), (0.8, "thud", 0.7), (1.3, "growl", 0.6)]),
    # 52 Then a voice whispered,
    dict(w=166, d="Then a voice whispered: Kai freezes, eyes wide, glowing eyes under the couch behind him",
         set=dict(lava=False, night=True, under=1.0), chars=[("kai", "terror", (SOFA[0] + 4.0, SOFA[1] - 5.4, 0.0), 0, [("tremble", 1.0)])],
         cam=("move", (SOFA[0] + 5, -14, 3.6), (SOFA[0] + 4.6, -11, 4.2), (SOFA[0] + 3.0, SOFA[1] - 5.4, 4.0), (SOFA[0] + 3.0, SOFA[1] - 5.4, 4.4), 28, dict(fstop=3.0)),
         sfx=[(0.1, "whisper", 1.0), (0.6, "heartbeat", 1.0)]),
    # 53 soft and kind.
    dict(w=170, d="soft and kind: Kai's face, he almost smiles, eyes pulled toward the dark",
         set=dict(lava=False, night=True, under=1.0), chars=[("kai", "relief", (SOFA[0] + 2.0, SOFA[1] - 4.4, 0.0), 0, [("tremble", 0.5)])],
         cam=("push", (SOFA[0] + 2.0, SOFA[1] - 4.4, 4.5), 8.0, 4.4, 0, 2, 40, dict(fstop=2.0)), hand=0.2,
         sfx=[(0.2, "whisper", 0.9), (0.9, "heartbeat", 0.8)]),
    # 54 Come down, Kai,
    dict(w=173, d="Come down, Kai: a pale hand creeps out toward the camera",
         set=dict(lava=False, night=True, under=1.0), chars=[], hook=hf_hand,
         cam=("move", (SOFA[0] + 1, -12, 2.0), (SOFA[0] + 1, -8, 1.2), (SOFA[0] + 1, SOFA[1] - 3, 0.7), (SOFA[0] + 1, SOFA[1] - 4, 0.6), 34, dict(fstop=2.4)),
         crash=(0.3, 34, 46, 0.4), sfx=[(0.1, "whisper", 1.0), (0.5, "scratch", 0.7)]),
    # 55 the floor isn't lava.
    dict(w=176, d="the floor isn't lava: wide room, dark gap glowing, Kai small, hold then black",
         set=dict(lava=False, night=True, under=1.0), chars=[("kai", "terror", (SOFA[0] + 2.0, SOFA[1] - 4.4, 0.0), 0, [("tremble", 1.0)])],
         cam=("move", (-4, -26, 8), (0, -20, 5), (SOFA[0], SOFA[1], 2), (SOFA[0], SOFA[1], 2), 24, dict(fstop=8.0)), shake=0.3,
         sfx=[(0.1, "whisper", 1.0), (0.8, "heartbeat", 1.0), (1.4, "growl", 0.7)]),
]

direct(V, SPEC, living_room, cast)
