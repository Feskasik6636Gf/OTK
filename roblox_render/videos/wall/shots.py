"""wall / "The wall around our city gets one step closer every night..." — Ben (12), a wall, a bell, a conveyor town.
Shots keyed to script word indices (audio/words.json), built with rbx.kit2.direct."""
from shotkit import *
from rbx import story
from rbx.story import *
from rbx.kit2 import *
import math, random
from mathutils import Vector

V = Video(__file__)
story.bind(V)

BEN = (-3.0, 4.0, 0.0)


# ================================================================== set
def wall_city(t0, t1, tod="day", wy=70.0, slot=0.0, slide=0.0, room=False, chalk=False):
    o = type("O", (), {})()
    if tod == "night":
        world((0.03, 0.04, 0.09), 0.5)
        sc_, scol = 0.6, (0.55, 0.65, 1.0)
    elif tod == "dawn":
        world((0.75, 0.6, 0.55), 0.8)
        sc_, scol = 2.4, (1.0, 0.75, 0.55)
    else:
        world((0.62, 0.68, 0.78), 1.0)
        sc_, scol = 3.0, (1.0, 0.97, 0.92)
    light("sun", "SUN", (0, 0, 60), sc_, scol, 2.0, rot=(48, 0, 28))
    light("fill", "AREA", (0, -40, 30), 22000 if tod != "night" else 9000, (0.85, 0.9, 1.0), 40, target=(0, 20, 5))
    if room:
        return bedroom(o)
    root = empty("townroot", (0, 0, 0))
    o.root = root
    plane("ground", 700, 700, (0, 0, 0), sets.checker_mat("belt", "#9a9a98", "#8a8a88", 0.22, 0.8), parent=root)
    # the wall: a gigantic glass-smooth slab
    glass = mat("wallglass", (0.88, 0.92, 0.97), 0.08, metal=0.3, spec=0.8)
    box("wall", (900, 10, 900), (0, wy, 440), glass, 0.0)
    for k in range(9):
        W.cloud(f"cl{k}", (-160 + k * 42, wy - 60 - (k % 3) * 20, 110 + (k * 37) % 120), 5.0, None, k)
    # town
    cols = ["#e2725b", "#f2c14e", "#6fb3e0", "#9b8fd6", "#f0f0f0", "#8fd18c", "#f59bb5"]
    spots = [(-34, -8), (-24, 18), (-34, 34), (-12, 36), (26, 20), (34, 4), (36, 36), (-40, 14), (24, -10), (-26, -22), (30, -24), (6, -26)]
    for k, (x, y) in enumerate(spots):
        w_, d_, h_ = 8 + (k % 3), 7 + (k % 2), 6 + (k % 4)
        box(f"h{k}", (w_, d_, h_), (x, y, h_ / 2), M(cols[k % 7], 0.7), 0.15, parent=root)
        box(f"r{k}", (w_ + 0.8, d_ + 0.8, 1.2), (x, y, h_ + 0.6), M("#8a3a2a" if k % 2 else "#4a5568", 0.7), 0.2, parent=root)
        box(f"d{k}", (1.4, 0.2, 2.6), (x, y - d_ / 2 - 0.05, 1.3), M("#3a2a20", 0.7), 0.03, parent=root)
    # market stalls close to the wall
    for k, x in enumerate((-16, -6, 6, 16)):
        sy = wy - 18
        box(f"st{k}", (5, 2.4, 2.2), (x, sy, 1.1), M("#a0703f", 0.7), 0.08, parent=root)
        box(f"aw{k}", (5.6, 3.4, 0.3), (x, sy - 0.4, 4.2), M(["#e8423a", "#2f8fd8", "#f2c14e", "#63c06a"][k], 0.7), 0.05, parent=root,
            rot=(-14, 0, 0))
        for sx in (-1, 1):
            cyl(f"sp{k}{sx}", 0.12, 3.2, (x + sx * 2.5, sy - 1.5, 2.2), M("#d8d4cc", 0.5), verts=8, parent=root)
        box(f"cr{k}", (1.2, 1.2, 1.2), (x + 1.4, sy - 2.4, 0.6), M("#c8a36a", 0.8), 0.05, parent=root)
    # bell tower
    tx, ty = 14.0, 12.0
    box("tower", (4.4, 4.4, 17), (tx, ty, 8.5), M("#d8d0c0", 0.7), 0.12, parent=root)
    cyl("troof", 3.6, 3.6, (tx, ty, 18.8), M("#8a3a2a", 0.6), verts=4, r2=0.2, rot=(0, 0, 45), parent=root)
    box("tarch", (3.0, 4.6, 2.6), (tx, ty, 15.4), M("#2a1a14", 0.8), 0.05, parent=root)
    piv = empty("bellpiv", (tx, ty, 16.6), parent=root)
    sphere("bell", 1.0, (0, 0, -0.8), M("#e2b23a", 0.25, metal=0.9), (1, 1, 1.25), parent=piv, seg=14)
    sphere("clapper", 0.25, (0, 0, -1.9), M("#3a3a3a", 0.4, metal=0.8), parent=piv, seg=8)
    o.bell = piv
    if chalk:
        box("chalkline", (26, 0.3, 0.06), (0, wy - 9.0, 0.04), M("#ffffff", 0.9), 0.0, parent=root)
    if slot > 0:
        box("slot", (16, 3.0, 7), (0, wy - 3.5, 3.5), M("#050303", 0.9), 0.0)
        box("slotglow", (14, 0.2, 5.6), (0, wy - 2.2, 3.0), emitm("#ff4a1a", 3.0 * slot), 0.0)
        Mt = M("#d8d4cc", 0.5)
        for k in range(9):
            x = -7 + k * 1.75
            box(f"tu{k}", (0.9, 1.6, 1.8), (x, wy - 4.4, 6.6), Mt, 0.1)
            box(f"tl{k}", (0.9, 1.6, 1.8), (x + 0.4, wy - 4.4, 0.9), Mt, 0.1)
        light("slotl", "POINT", (0, wy - 12, 3), 6000 * slot, (1.0, 0.35, 0.15), 1.0)
    if slide:
        root.keyframe_insert("location", frame=F(t0))
        root.location = (0, slide, 0)
        root.keyframe_insert("location", frame=F(t1))
    return o


def bedroom(o):
    Mf = sets.checker_mat("bedfloor", "#c8b090", "#b89c78", 0.3, 0.7)
    plane("bfloor", 40, 40, (0, 0, 0), Mf)
    Mw = M("#cfd8e4", 0.9)
    box("bback", (40, 0.5, 14), (0, 12, 7), Mw, 0)
    box("bleft", (0.5, 40, 14), (-14, 0, 7), Mw, 0)
    box("bright", (0.5, 40, 14), (14, 0, 7), Mw, 0)
    box("bed", (8, 11, 2.2), (8, 6, 1.1), M("#5a7fb8", 0.8), 0.3)
    box("pillow", (3.6, 2.4, 0.8), (8, 10.2, 2.5), M("#ffffff", 0.9), 0.3)
    box("window", (6, 0.3, 5), (0, 11.6, 7.5), emitm("#bfd8ff", 2.5), 0.05)
    box("desk", (7, 3, 3.2), (-9, 9, 1.6), M("#a0703f", 0.7), 0.08)
    for k in range(6):                                  # chalk marks drawn straight -> found crooked
        box(f"cm{k}", (0.18, 5.0, 0.03), (-8 + k * 2.4, -2.0, 0.05), M("#ffffff", 0.9), 0.0, rot=(0, 0, 14 + k * 0.6))
    light("room", "AREA", (0, -6, 16), 18000, (1.0, 0.95, 0.85), 14, target=(0, 4, 2))
    return o


def ring(ob, times, amp=26):
    for t in times:
        for dt, a in ((-0.02, 0), (0.12, amp), (0.3, -amp * 0.8), (0.5, amp * 0.5), (0.7, 0)):
            ob.rotation_euler = (math.radians(a), 0, 0)
            ob.keyframe_insert("rotation_euler", frame=F(t + dt))


def h_ring(*offs):
    def f(ctx):
        ring(ctx["set"].bell, [ctx["t0"] + x for x in offs])
        for x in offs:
            sfx(ctx["t0"] + x, "bell", 1.0)
    return f


def h_slide_all(ctx):
    """Parent the characters to the sliding town."""
    r = getattr(ctx["set"], "root", None)
    if r is not None:
        for ch in ctx["chars"].values():
            ch.root.parent = r


def chain(*hooks):
    def f(ctx):
        for h in hooks:
            h(ctx)
    return f


# ================================================================== cast
def f_hale(t0, t1, expr="neutral", loc=(0, 0, 0), rot=0.0):
    return story._live(chars.teacher("Hale", loc=loc, rot=rot), t0, t1, expr)


def f_mayor(t0, t1, expr="neutral", loc=(0, 0, 0), rot=0.0):
    m = story.mayor(t0, t1, expr)
    m.pose(t0, loc=loc, rot=rot)
    return m


def f_town(i):
    def f(t0, t1, expr="neutral", loc=(0, 0, 0), rot=0.0):
        k = story.townie(i, t0, t1, expr)
        k.pose(t0, loc=loc, rot=rot)
        return k
    return f


cast = dict(
    ben=mkcast("Ben", skin="#d9b48f", shirt="#e8b520", pants="#2f3f6a", hair="messy", hair_color="#1d1714", face="kid",
               vneck="#ffe08a"),
    hale=f_hale, mayor=f_mayor, t1=f_town(2), t2=f_town(5), t3=f_town(7),
)

WALL = 70.0
TOWER = (14.0, 12.0)
MAYOR = (10.0, 6.0, 0.0)


# ================================================================== the shots
SPEC = [
    # 1 HOOK: from the ground, rip up the glass wall to the sky
    dict(w=0, d="HOOK: crash-zoom up the glass wall into the clouds",
         set=dict(wy=40.0), chars=[("ben", "gasp", (0, -4, 0), 0, [("lookup",)])],
         cam=("move", (0, -2, 1.4), (0, -14, 30), (0, 40, 12), (0, 40, 120), 22, dict(fstop=12.0)),
         crash=(0.3, 22, 15, 0.35), shake=0.5, sfx=[(0, "whoosh", 0.9), (0.2, "rumble", 0.8), (0.5, "rise", 0.6)]),
    # 2 gets one step
    dict(w=5, d="gets one step closer: a huge footprint-like thud, the wall tilts in frame",
         set=dict(wy=40.0), chars=[],
         cam=("move", (-10, -20, 6), (10, -26, 14), (0, 40, 40), (0, 40, 80), 20, dict(fstop=12.0, roll=-5, roll1=5)),
         shake=0.6, sfx=[(0.1, "boom", 0.9), (0.2, "grind", 0.6)]),
    # 3 every night.
    dict(w=9, d="every night: time-lapse, the town lamps, the wall edging forward",
         set=dict(wy=40.0, tod="night"), chars=[],
         cam=("move", (-30, -20, 4), (30, -20, 6), (-10, 20, 6), (10, 20, 6), 24, dict(fstop=8.0)),
         sfx=[(0, "crickets", 0.5), (0.5, "bell", 0.5)]),
    # 4 It's taller than the clouds
    dict(w=11, d="It's taller than the clouds: tilt up past clouds, dizzying",
         set=dict(wy=60.0), chars=[],
         cam=("move", (0, -20, 3), (0, -26, 30), (0, 60, 40), (0, 60, 260), 18, dict(fstop=14.0)),
         sfx=[(0, "wind", 0.8), (0.4, "rise", 0.7)]),
    # 5 and smooth as glass.
    dict(w=16, d="and smooth as glass: macro glide along the mirror wall, a tiny Ben reflected",
         set=dict(wy=40.0), chars=[("ben", "smile", (0, 30, 0), 180, [("act", "reach", 0.2)])],
         cam=("move", (-8, 24, 4), (8, 25, 5), (-4, 34.6, 4), (4, 34.6, 4.6), 36, dict(fstop=2.4)),
         sfx=[(0.1, "sparkle", 0.5), (0.5, "squeak", 0.4)]),
    # 6 Last year,
    dict(w=20, d="Last year: the horizon, a thin white line very far away",
         set=dict(wy=240.0), chars=[],
         cam=("move", (0, -30, 6), (0, -10, 12), (0, 240, 20), (0, 240, 30), 30, dict(fstop=14.0)), sfx=[(0, "wind", 0.5)]),
    # 7 10 miles away.
    dict(w=24, d="10 miles away: 10 MILES pops on the empty plain",
         set=dict(wy=240.0), chars=[("ben", "neutral", (0, 0, 0), 180, [])],
         fx=[("text", "10 MILES", (0, 22, 9), 0.3, 3.0, "#ffffff")],
         cam=("push", (0, 0, 5), 14.0, 8.0, 160, 6, 26, dict(yaw1=200)), sfx=[(0.3, "pop", 0.6)]),
    # 8 Now it's
    dict(w=27, d="Now it's at the market: whip to the wall right behind the stalls",
         set=dict(wy=52.0), chars=[],
         cam=("move", (-20, 10, 6), (6, 28, 5), (0, 52, 8), (0, 52, 8), 24, dict(fstop=8.0)),
         crash=(0.35, 24, 15, 0.2), sfx=[(0, "whoosh", 0.9), (0.4, "boom", 0.8)]),
    # 10 The mayor rings a bell
    dict(w=32, d="The mayor rings a bell: mayor hauls the rope, bell swings",
         set=dict(wy=52.0), chars=[("mayor", "joy", MAYOR, -30, [("pose", 0, dict(armL=(160, 10), armR=(160, 10)))])],
         hook=h_ring(0.5, 1.3),
         cam=("move", (4, -4, 4), (6, -2, 8), (11, 10, 10), (13, 12, 14), 28, dict(fstop=4.0)), sfx=[(0.1, "rope", 0.7)]),
    # 11 for every step.
    dict(w=36, d="a bell for every step: big bell swing, camera tilts up under it",
         set=dict(wy=52.0), chars=[],
         hook=h_ring(0.1, 0.9, 1.7),
         cam=("move", (10, 6, 3), (14, 10, 6), (14, 12, 16.4), (14, 12, 16.0), 24, dict(fstop=4.0)), crash=(0.1, 24, 16, 0.15),
         shake=0.5, sfx=[(0.1, "rumble", 0.4)]),
    # 12 I'm Ben,
    dict(w=40, d="I'm Ben: hero low orbit",
         set=dict(wy=52.0), chars=[("ben", "smile", BEN, 0, [("act", "wave", 0.0), ("talk",)])],
         cam=("orbit", (-3, 4, 4.0), 8.5, -26, 24, -10, 26), sfx=[(0, "whoosh", 0.5), (0.3, "sparkle", 0.4)]),
    # 13 I'm 12,
    dict(w=42, d="I'm 12: arms up, 12 pops, crash zoom",
         set=dict(wy=52.0), chars=[("ben", "happy", BEN, 0, [("act", "cheer", 0.0), ("talk",)])],
         fx=[("text", "12", (0.2, 2.0, 8.6), 0.4, 3.4, "#ffe14a"), ("sparkle", (0.2, 1.8, 8.8), 0.4, 1.2, 10)],
         cam=("push", (-3, 4, 4.8), 10.0, 6.4, 8, -4, 28, dict(yaw1=-10)), crash=(0.4, 28, 20, 0.14),
         sfx=[(0.4, "pop", 0.8), (0.4, "ding", 0.6)]),
    # 14 and I don't trust bells.
    dict(w=44, d="and I don't trust bells: Ben squints at the tower, side-eye",
         set=dict(wy=52.0), chars=[("ben", "sus", BEN, 20, [("act", "cross", 0.1, "sus"), ("talk",)])],
         hook=h_ring(1.2),
         cam=("push", (-3, 4, 4.7), 8.0, 4.8, -26, 2, 36, dict(yaw1=-8)), sfx=[(0.3, "click", 0.4)]),
    # 15 The wall protects us,
    dict(w=49, d="The wall protects us: Mr. Hale, official pose",
         set=dict(wy=52.0), chars=[("hale", "smile", (-3, 2, 0), 0, [("act", "cross", 0.1), ("talk",)])],
         cam=("push", (-3, 2, 4.8), 9.0, 5.6, 14, -6, 30, dict(yaw1=-10)), sfx=[(0.1, "whoosh", 0.4)]),
    # 16 Mr. Hale says.
    dict(w=53, d="Mr. Hale says: two-shot, Ben doubtful next to Hale",
         set=dict(wy=52.0), chars=[("hale", "smile", (-0.6, 2, 0), -20, [("talk",)]), ("ben", "sus", (-6.4, 2.4, 0), 30, [])],
         cam=("move", (4, -9, 5), (2, -8, 5.2), (-3.4, 2, 4.4), (-3.4, 2, 4.4), 30, dict(fstop=3.0)), sfx=[(0.2, "click", 0.4)]),
    # 17 Outside is worse.
    dict(w=56, d="Outside is worse: dark clouds beyond, a long shadow across the street",
         set=dict(wy=52.0, tod="night"), chars=[("hale", "worried", (-3, 2, 0), 0, [("talk",), ("act", "point", 0.2)])],
         cam=("push", (-3, 2, 4.6), 10.0, 6.0, -24, 2, 30, dict(yaw1=12)), sfx=[(0.2, "wind", 0.7), (0.5, "growl", 0.5)]),
    # 18 Then why
    dict(w=59, d="Then why: Ben turns, brows up, question",
         set=dict(wy=52.0), chars=[("ben", "confused", BEN, 0, [("act", "shrug", 0.0), ("talk",)])],
         cam=("push", (-3, 4, 4.8), 7.5, 5.0, 10, 2, 36, dict(yaw1=-14)), sfx=[(0.1, "click", 0.4)]),
    # 19 is it coming for us?
    dict(w=62, d="is it coming for us: Ben points up at the wall, camera cranes to its face",
         set=dict(wy=52.0), chars=[("ben", "angry", BEN, 180, [("act", "point", 0.0), ("talk",)])],
         cam=("move", (6, -4, 3), (6, 8, 7), (-3, 4, 4.4), (0, 52, 14), 24, dict(fstop=6.0)), crash=(0.5, 24, 16, 0.2),
         sfx=[(0.3, "whoosh", 0.7), (0.6, "boom", 0.5)]),
    # 20 So last night,
    dict(w=66, d="So last night: Ben at night with a piece of chalk",
         set=dict(wy=52.0, tod="night", chalk=False), chars=[("ben", "determined", (0, 38, 0), 180, [("pose", 0, dict(armR=(70, 6)))])],
         cam=("orbit", (0, 38, 3.6), 9.0, 140, 200, -8, 30), sfx=[(0, "crickets", 0.6), (0.4, "footsteps", 0.5)]),
    # 21 I drew a chalk line
    dict(w=69, d="I drew a chalk line: macro on the chalk scratching the pavement",
         set=dict(wy=52.0, tod="night", chalk=True), chars=[("ben", "determined", (0, 42, 0), 180, [("pose", 0, dict(torso=(0, 40, 0), armR=(85, 6), hipz=-1.0, legL=(60, 4), legR=(60, 4)))])],
         cam=("move", (4, 38, 1.6), (-6, 38, 1.4), (0, 43, 0.5), (-6, 43, 0.3), 40, dict(fstop=2.4)), sfx=[(0, "scratch", 0.9), (0.6, "scratch", 0.7)]),
    # 22 on the ground,
    dict(w=74, d="on the ground: the white line stretching away across the plaza, dolly low",
         set=dict(wy=52.0, tod="night", chalk=True), chars=[],
         cam=("move", (-12, 40, 0.7), (12, 40, 0.7), (-6, 43, 0.1), (6, 43, 0.1), 28, dict(fstop=3.0)), sfx=[(0.1, "scratch", 0.6)]),
    # 23 right in front of the wall.
    dict(w=77, d="right in front of the wall: Ben stands up before the glass, tiny",
         set=dict(wy=52.0, tod="night", chalk=True), chars=[("ben", "neutral", (0, 40, 0), 180, [("act", "hold", 0.0)])],
         cam=("move", (0, 20, 3), (0, 26, 12), (0, 44, 6), (0, 52, 30), 20, dict(fstop=10.0)), sfx=[(0.2, "wind", 0.7), (0.5, "rise", 0.4)]),
    # 24 This morning,
    dict(w=83, d="This morning: dawn light across the plaza, Ben returns",
         set=dict(wy=52.0, tod="dawn", chalk=True), chars=[("ben", "sleepy", (2, 30, 0), 180, [("walk", (0, 40, 0), 1.6)])],
         cam=("move", (-12, 24, 3), (8, 28, 4), (0, 44, 3), (0, 44, 3), 26, dict(fstop=6.0)), sfx=[(0.1, "wind", 0.4), (0.4, "sparkle", 0.4)]),
    # 25 the line was still there.
    dict(w=85, d="the line was still there: the chalk line, untouched, glowing in dawn light",
         set=dict(wy=52.0, tod="dawn", chalk=True), chars=[("ben", "gasp", (4, 40, 0), 180, [])],
         cam=("move", (-4, 33, 1.4), (4, 35, 1.8), (0, 43, 0.2), (0, 43, 0.2), 30, dict(fstop=2.8)), crash=(0.5, 30, 22, 0.2),
         sfx=[(0.3, "gasp", 0.6), (0.5, "ding", 0.7)]),
    # 26 The wall hadn't moved.
    dict(w=90, d="The wall hadn't moved: Ben compares the wall and the line, locked-off then slow push",
         set=dict(wy=52.0, tod="dawn", chalk=True), chars=[("ben", "confused", (0, 36, 0), 180, [("act", "shrug", 0.2)])],
         cam=("push", (0, 40, 4), 18.0, 10.0, 180, 4, 24, dict(yaw1=185)), sfx=[(0.3, "click", 0.5)]),
    # 27 Last week's chalk marks
    dict(w=94, d="Last week's chalk marks: Ben's bedroom, chalk lines on the floor",
         set=dict(room=True), chars=[("ben", "neutral", (-2, 0, 0), 0, [])],
         cam=("move", (-10, -12, 6), (0, -10, 8), (-2, 0, 2), (0, 0, 1), 26, dict(fstop=5.0)), sfx=[(0.1, "click", 0.5)]),
    # 28 in my bedroom
    dict(w=98, d="in my bedroom: slow pan along the marks",
         set=dict(room=True), chars=[],
         cam=("move", (-14, -8, 3), (10, -8, 3), (-6, -2, 0), (6, -2, 0), 30, dict(fstop=4.0)), sfx=[(0.2, "wind", 0.4)]),
    # 29 were crooked.
    dict(w=101, d="were crooked: tilt the camera, the marks all lean the same way",
         set=dict(room=True), chars=[("ben", "sus", (-2, -4, 0), 0, [("act", "hands_head", 0.3)])],
         cam=("move", (0, -14, 14), (0, -10, 20), (0, -2, 0), (0, -2, 0), 28, dict(fstop=5.0, roll=0, roll1=-14)),
         crash=(0.4, 28, 20, 0.2), sfx=[(0.3, "gasp", 0.4), (0.6, "creak", 0.6)]),
    # 30 It wasn't the wall,
    dict(w=103, d="It wasn't the wall: Ben sits up, eureka, light on his face",
         set=dict(wy=52.0), chars=[("ben", "gasp", BEN, 0, [("act", "hands_head", 0.0)])],
         cam=("push", (-3, 4, 4.8), 8.0, 4.8, -12, 0, 34, dict(yaw1=12)), sfx=[(0.15, "gasp", 0.6), (0.2, "ding", 0.5)]),
    # 31 it was the ground.
    dict(w=107, d="it was the ground: camera dives to the pavement, the checker pattern creeping",
         set=dict(wy=52.0, slide=6.0), chars=[],
         cam=("move", (-3, -4, 6), (-3, 0, 1.0), (-3, 4, 0.5), (-3, 8, 0.0), 24, dict(fstop=3.5)),
         crash=(0.3, 24, 16, 0.2), sfx=[(0.1, "rise", 0.6), (0.5, "grind", 0.7)]),
    # 32 The whole town was
    dict(w=111, d="The whole town was: aerial, the town glides toward the wall",
         set=dict(wy=60.0, slide=8.0), chars=[],
         cam=("move", (0, -34, 40), (0, -30, 52), (0, 24, 4), (0, 24, 4), 22, dict(fstop=10.0)),
         sfx=[(0.1, "grind", 0.8), (0.6, "creak", 0.5)]),
    # 33 sliding, slowly,
    dict(w=115, d="sliding, slowly: low side tracking, houses drift past",
         set=dict(wy=60.0, slide=10.0), chars=[("ben", "scared", (-3, 8, 0), 0, [])], hook=h_slide_all,
         cam=("move", (-18, -2, 2.6), (14, -2, 3.2), (-6, 8, 3), (-2, 8, 3), 28, dict(fstop=5.0)),
         sfx=[(0.1, "grind", 0.8), (0.7, "wind", 0.4)]),
    # 34 like a conveyor belt.
    dict(w=117, d="like a conveyor belt: ground-level shot, the checker slides under the houses",
         set=dict(wy=60.0, slide=12.0), chars=[],
         cam=("move", (30, 6, 1.0), (-10, 6, 1.4), (10, 14, 1.0), (-20, 14, 3.0), 26, dict(fstop=5.0)),
         sfx=[(0.1, "grind", 1.0), (0.4, "creak", 0.6)]),
    # 35 I ran to the mayor.
    dict(w=121, d="I ran to the mayor: Ben sprints across the plaza, camera tracks backwards",
         set=dict(wy=52.0), chars=[("ben", "scared", (-12, 0, 0), 90, [("run", (8, 4, 0))])],
         cam=("move", (-4, -8, 2.4), (14, -8, 3.0), (-8, 2, 3), (10, 4, 3), 24, dict(fstop=6.0)),
         shake=0.5, sfx=[(0, "footsteps", 0.9), (0.2, "crowd", 0.3)]),
    # 36 He was ringing
    dict(w=126, d="He was ringing: the mayor, pulling the rope, bell blurring",
         set=dict(wy=52.0), chars=[("mayor", "joy", MAYOR, -30, [("pose", 0, dict(armL=(165, 10), armR=(165, 10)))])],
         hook=h_ring(0.2, 0.9, 1.6),
         cam=("move", (4, -4, 3), (8, -1, 6), (11, 8, 5), (12, 10, 12), 26, dict(fstop=4.0)), crash=(0.2, 26, 18, 0.2),
         sfx=[(0.1, "rope", 0.6)]),
    # 37 the bell, smiling.
    dict(w=130, d="the bell, smiling: the mayor's grin, bell swinging behind",
         set=dict(wy=52.0), chars=[("mayor", "joy", MAYOR, -20, [("talk",), ("act", "cross", 0.0, "joy")])],
         hook=h_ring(0.3, 1.1),
         cam=("push", (10, 6, 4.8), 9.0, 4.8, -10, -8, 30, dict(yaw1=12)), sfx=[(0.2, "zombie", 0.4)]),
    # 38 You noticed,
    dict(w=132, d="You noticed: mayor close-up, eyes glint",
         set=dict(wy=52.0), chars=[("mayor", "smug", MAYOR, 0, [("talk",)])],
         cam=("push", (10, 6, 5.0), 7.0, 4.0, 0, 0, 40, dict(fstop=1.8)), crash=(0.1, 40, 56, 0.4), sfx=[(0.1, "whisper", 0.6)]),
    # 39 he whispered.
    dict(w=134, d="he whispered: extreme close on his lips, Ben's frightened face over the shoulder",
         set=dict(wy=52.0), chars=[("mayor", "smile", (10, 6, 0), 0, [("talk",)]), ("ben", "terror", (6.6, 4.4, 0), -30, [])],
         cam=("move", (12, -1, 5.2), (11, 1.4, 5.2), (10, 6, 5.0), (10, 6, 5.0), 50, dict(fstop=1.8)), sfx=[(0.1, "whisper", 0.8), (0.5, "heartbeat", 0.8)]),
    # 40 Good, now you
    dict(w=136, d="Good, now you: the mayor lifts a finger to his ear",
         set=dict(wy=52.0), chars=[("mayor", "joy", MAYOR, 0, [("talk",), ("act", "point", 0.2)])],
         cam=("orbit", (10, 6, 4.8), 8.0, -28, 28, 0, 30), sfx=[(0.2, "bell", 0.6)]),
    # 41 can hear it.
    dict(w=140, d="can hear it: silence, then the grinding sound grows, Ben hears it",
         set=dict(wy=52.0, slot=0.4), chars=[("ben", "scared", (6.6, 4.4, 0), 0, [("act", "hands_face", 0.3)])],
         cam=("push", (6.6, 4.4, 4.6), 8.0, 4.6, 10, 2, 36, dict(yaw1=-12)), sfx=[(0.0, "grind", 1.0), (0.6, "rumble", 0.9)]),
    # 42 Under the wall,
    dict(w=142, d="Under the wall: low shot at the wall base, the ground shaking",
         set=dict(wy=52.0), chars=[],
         cam=("move", (0, 20, 1.2), (0, 36, 1.6), (0, 52, 3), (0, 52, 3), 22, dict(fstop=6.0)),
         shake=0.9, sfx=[(0.0, "rumble", 1.0), (0.4, "grind", 0.9)]),
    # 43 a dark slot
    dict(w=145, d="a dark slot: the slot cracks open at the base, red glow",
         set=dict(wy=52.0, slot=1.0), chars=[],
         cam=("move", (0, 24, 2.0), (0, 38, 3.6), (0, 52, 3.5), (0, 52, 3.5), 26, dict(fstop=5.0)),
         crash=(0.3, 26, 16, 0.25), shake=0.7, sfx=[(0.0, "boom", 1.0), (0.3, "grind", 1.0)]),
    # 44 had opened.
    dict(w=148, d="had opened: wide, the slot gaping, the town tiny in front",
         set=dict(wy=52.0, slot=1.0), chars=[("ben", "terror", (-3, 30, 0), 180, [("act", "recoil", 0.0)])],
         cam=("move", (4, 16, 3), (-6, 18, 8), (0, 52, 4), (0, 52, 8), 22, dict(fstop=8.0)), sfx=[(0.2, "gasp", 0.5), (0.4, "rumble", 0.7)]),
    # 45 Stone teeth
    dict(w=150, d="Stone teeth: macro on the stone teeth, red light inside",
         set=dict(wy=52.0, slot=1.0), chars=[],
         cam=("move", (-8, 40, 2.4), (6, 41, 3.6), (-2, 49, 3.5), (2, 49, 3.5), 36, dict(fstop=2.6)),
         crash=(0.1, 36, 50, 0.3), sfx=[(0.1, "grind", 1.0), (0.5, "scratch", 0.6)]),
    # 46 ground
    dict(w=152, d="ground: the teeth grinding, sparks fly",
         set=dict(wy=52.0, slot=1.2), chars=[], fx=[("debris", (0, 48, 4), (6, 2, 2), 0.1, 16, 6)],
         cam=("push", (0, 49, 4.0), 12.0, 7.0, 0, 6, 34), shake=0.8, sfx=[(0.0, "grind", 1.0), (0.2, "crash", 0.8)]),
    # 47 in the dark.
    dict(w=154, d="in the dark: peering into the slot, only the glow and shapes",
         set=dict(wy=52.0, slot=1.5), chars=[],
         cam=("move", (0, 40, 3.5), (0, 46, 3.5), (0, 52, 3.5), (0, 55, 3.5), 28, dict(fstop=3.0)), sfx=[(0.2, "growl", 0.9)]),
    # 48 Every house leaned
    dict(w=156, d="Every house leaned: the houses tilt toward the slot, camera rolls",
         set=dict(wy=52.0, slot=1.0, slide=4.0), chars=[],
         cam=("move", (-20, -10, 6), (8, -8, 5), (-4, 30, 4), (0, 40, 4), 22, dict(fstop=8.0, roll=-5, roll1=6)),
         shake=0.6, sfx=[(0.1, "creak", 0.9), (0.6, "grind", 0.8)]),
    # 49 toward it.
    dict(w=159, d="toward it: Ben alone, leaning toward the slot against his will",
         set=dict(wy=52.0, slot=1.0, slide=3.0), chars=[("ben", "terror", (-3, 30, 0), 180, [("pose", 0, dict(torso=(0, 14, 0)))])], hook=h_slide_all,
         cam=("push", (-3, 30, 4.6), 10.0, 6.0, 160, 6, 28, dict(yaw1=190)), shake=0.5, sfx=[(0.1, "grind", 0.9)]),
    # 50 We never had
    dict(w=161, d="We never had: Ben realises, face lit red from the slot",
         set=dict(wy=52.0, slot=1.0), chars=[("ben", "shock", BEN, 0, [("talk",)])],
         lights=[("POINT", (-3, 20, 5), 3000, (1.0, 0.3, 0.15), 0.8, (-3, 4, 4.5))],
         cam=("push", (-3, 4, 4.8), 8.0, 4.6, -10, 0, 38, dict(yaw1=10)), crash=(0.3, 38, 52, 0.4), sfx=[(0.2, "heartbeat", 0.9)]),
    # 51 a wall problem.
    dict(w=164, d="a wall problem: wide shot, the whole plaza leaning, mayor smiling by the bell",
         set=dict(wy=52.0, slot=1.0), chars=[("mayor", "joy", MAYOR, -20, [])],
         hook=h_ring(0.5),
         cam=("move", (-20, -12, 8), (6, -16, 12), (0, 30, 6), (0, 30, 8), 22, dict(fstop=9.0)), sfx=[(0.3, "grind", 0.7)]),
    # 53 being fed.
    dict(w=167, d="We were being fed: Ben small in front of the glowing slot, fade of hope",
         set=dict(wy=52.0, slot=1.2), chars=[("ben", "terror", (0, 38, 0), 180, [("tremble", 0.8)])],
         cam=("move", (0, 20, 3), (0, 28, 5), (0, 40, 4), (0, 52, 3), 24, dict(fstop=7.0)), shake=0.4,
         sfx=[(0.2, "heartbeat", 1.0), (0.6, "grind", 0.9)]),
    # 54 The bell rang
    dict(w=171, d="The bell rang: last ring, the bell swings hard",
         set=dict(wy=52.0, slot=1.2), chars=[],
         hook=h_ring(0.1, 0.8, 1.5),
         cam=("move", (14, 4, 4), (14, 8, 10), (14, 12, 16), (14, 12, 17), 24, dict(fstop=4.0)), crash=(0.1, 24, 14, 0.2),
         sfx=[(0.0, "rumble", 0.7)]),
    # 55 once more,
    dict(w=174, d="once more: wide, the whole town glides the last metres, shadow of the wall falls over it",
         set=dict(wy=46.0, slot=1.2, slide=3.0, tod="night"), chars=[],
         cam=("move", (0, -34, 30), (0, -26, 20), (0, 30, 6), (0, 40, 6), 22, dict(fstop=9.0)), shake=0.5,
         sfx=[(0.2, "grind", 0.9), (0.5, "bell", 0.8)]),
    # 56 one step left.
    dict(w=176, d="one step left: Ben's eyes, the red glow in them, hold, fade to black",
         set=dict(wy=46.0, slot=1.5, tod="night"), chars=[("ben", "terror", (0, 36, 0), 0, [("tremble", 1.0)])],
         lights=[("POINT", (0, 48, 4), 4000, (1.0, 0.3, 0.15), 0.8, (0, 36, 4.6))],
         cam=("push", (0, 36, 4.7), 9.0, 4.0, 0, 0, 44, dict(fstop=1.8)), shake=0.4,
         sfx=[(0.0, "heartbeat", 1.0), (0.6, "bell", 1.0), (1.2, "grind", 1.0)]),
]

direct(V, SPEC, wall_city, cast)
