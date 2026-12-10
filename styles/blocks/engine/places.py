"""Places and props. A place is a function that builds a set; a prop is a function that builds a thing inside an empty.
Both are open: each video adds its own in world_blocks.py with @place('name') and @prop('name')."""
import math

import bpy

from kit import ball, box, empty, flat, mat, oval, rgb, rng, text, tube

PLACES, PROPS = {}, {}


def place(name):
    def add(fn):
        PLACES[name] = fn
        return fn
    return add


def prop(name):
    def add(fn):
        PROPS[name] = fn
        return fn
    return add


# ---------------------------------------------------------------------- light
TIMES = {
    #          sky: horizon, middle, top                 sun: color, power, height, side    sky light
    'day':    (('#c4e8ff', '#45adf5', '#1673dc'), ('#fff0d2', 4.2, 48, -38), 0.85),
    'sunset': (('#ffc36b', '#f58a6b', '#5d5aa8'), ('#ffb066', 4.0, 20, -58), 0.75),
    'night':  (('#4a6bb5', '#22397c', '#0d1842'), ('#a9c0ff', 1.9, 46, -40), 1.25),
}


def light(time='day', power=1.0):
    """The sky and the sun (or the moon)."""
    sky, (sc, sp, high, side), amb = TIMES[time]
    w = bpy.data.worlds.new('sky')
    bpy.context.scene.world = w
    if w.node_tree is None or not w.node_tree.nodes:
        w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    tc, sep, ramp, bg, out = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeBackground'), N('ShaderNodeOutputWorld')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, rgb(sky[0])
    e[1].position, e[1].color = 0.75, rgb(sky[2])
    m = e.new(0.22)
    m.color = rgb(sky[1])
    # what lights the scene is softer than what the camera sees
    lp, mx = N('ShaderNodeLightPath'), N('ShaderNodeMix')
    mx.inputs[2].default_value, mx.inputs[3].default_value = amb * power, 1.0
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
    nt.links.new(mx.outputs[0], bg.inputs['Strength'])
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs[0])
    if time == 'night':
        nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    else:                                                           # soft clouds, flatter near the horizon
        mp, tx, cl, over = N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMixRGB')
        mp.inputs['Scale'].default_value = (1.0, 1.0, 3.2)
        tx.inputs['Scale'].default_value, tx.inputs['Detail'].default_value, tx.inputs['Roughness'].default_value = 2.6, 8, 0.56
        for i, v in enumerate((0.5, 0.72, 0.0, 0.9)):
            cl.inputs[i + 1].default_value = v
        over.inputs[2].default_value = rgb('#ffffff' if time == 'day' else '#ffd9a8')
        for a, b in ((tc.outputs['Generated'], mp.inputs[0]), (mp.outputs[0], tx.inputs['Vector']), (tx.outputs[0], cl.inputs[0]), (cl.outputs[0], over.inputs[0]),
                     (ramp.outputs['Color'], over.inputs[1]), (over.outputs[0], bg.inputs['Color'])):
            nt.links.new(a, b)
    nt.links.new(bg.outputs[0], out.inputs[0])
    sun = bpy.data.lights.new('sun', 'SUN')
    sun.energy, sun.color, sun.angle = sp * power, rgb(sc)[:3], math.radians(3)
    o = bpy.data.objects.new('sun', sun)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (math.radians(90 - high), 0, math.radians(side))
    return o


def lamp(at, color='#ffc27a', power=60.0, size=0.25, parent=None):
    """A point of light (a bulb, a street lamp)."""
    d = bpy.data.lights.new('lamp', 'POINT')
    d.energy, d.color, d.shadow_soft_size = power, rgb(color)[:3], size
    o = bpy.data.objects.new('lamp', d)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.parent = at, parent
    return o


# ---------------------------------------------------------------------- pieces of town
def ground(color='#7cc35a', size=120):
    return box((size, size, 0.2), mat(color, 0.95, noise=0.13, scale=1.6), at=(0, 0, -0.13), r=0)


def house(at=(0, 0), w=4.2, h=3.2, wall='#f3d9a4', roof='#c9533c', door='#3a7d86', yaw=0, lit=False, sign=None, seed=0):
    """A house with its front at `at`, facing -Y (yaw turns it)."""
    g = empty('house', at=(at[0], at[1], 0))
    g.rotation_euler.z = math.radians(yaw)
    d = 3.4
    trim, glass = '#fffaf0', mat('#ffd77a', glow=2.2) if lit else mat('#8fd0ea', 0.12)
    box((w, d, h), mat(wall, 0.85, noise=0.05, scale=2), g, (0, d / 2, h / 2), r=0.05)
    box((w + 0.12, d + 0.12, 0.34), '#a59a8c', g, (0, d / 2, 0.17), r=0.05)
    slope = math.degrees(math.atan2(1.15, d / 2 + 0.3))
    for s in (-1, 1):                                              # two roof slopes with rows of tiles
        for i in range(4):
            k = (i + 0.5) / 4
            box((w + 0.6, 0.62, 0.13), mat(roof, 0.8, noise=0.1, scale=4), g, (0, d / 2 + s * (d / 2 + 0.3) * (1 - k), h + 1.15 * k + 0.03), (-s * slope, 0, 0), r=0.04)
    for s in (-1, 1):
        tri = flat([(-d / 2, 0), (d / 2, 0), (0, 1.1)], mat(wall, 0.85), g, (s * (w / 2 - 0.02), d / 2, h - 0.02), (0, 0, 90 * s))
        tri.scale = (1, 1, 1)
    box((0.5, 0.5, 1.1), '#b5694f', g, (w * 0.28, d * 0.72, h + 0.95), r=0.04)
    dx = -w * 0.24 if w > 3.4 else 0
    box((1.14, 0.12, 2.16), trim, g, (dx, -0.02, 1.08), r=0.03)
    box((0.92, 0.12, 2.0), door, g, (dx, -0.06, 1.0), r=0.03)
    for zz in (0.55, 1.42):
        box((0.62, 0.04, 0.6), door, g, (dx, -0.125, zz), r=0.015)
    ball(0.1, mat('#ffd257', 0.3, metal=0.6), g, (dx + 0.34, -0.16, 1.0))
    box((1.3, 0.55, 0.16), '#c8beb0', g, (dx, -0.28, 0.08), r=0.03)

    def window(x, z, ww=1.0, hh=1.0):
        box((ww + 0.2, 0.1, hh + 0.2), trim, g, (x, -0.02, z), r=0.03)
        box((ww, 0.06, hh), glass, g, (x, -0.055, z), r=0.01)
        box((0.07, 0.06, hh), trim, g, (x, -0.08, z), r=0.01)
        box((ww, 0.06, 0.07), trim, g, (x, -0.08, z), r=0.01)
        box((ww + 0.34, 0.26, 0.1), trim, g, (x, -0.1, z - hh / 2 - 0.12), r=0.025)
        r = rng('flowers', seed, x, z)
        for i in range(5):
            ball(0.15, r.choice(['#ff6f7d', '#ffd23e', '#ffffff', '#c77dff']), g, (x + (i - 2) * ww / 5.2, -0.17, z - hh / 2 - 0.01))
    if w > 3.4:
        window(w * 0.22, 1.5)
    if sign:
        box((w * 0.86, 0.14, 0.62), door, g, (0, -0.1, 2.62), r=0.05)
        text(sign, mat('#fffaf0', 0.5), g, (0, -0.185, 2.61), size=0.46, depth=0.01)
    return g


@prop('tree')
def _tree(g, leaf='#4fa64a', **o):
    tube(0.17, 1.5, mat('#8a5a38', 0.9, noise=0.15), g, (0, 0, 0.75), top=0.12, sides=8)
    for i, (x, y, z, s) in enumerate(((0, 0, 2.2, 1.5), (0.5, 0.1, 1.85, 1.0), (-0.52, -0.1, 1.95, 1.05), (0.1, -0.35, 2.7, 0.95))):
        box((s, s, s * 0.85), mat(leaf, 0.9, noise=0.14, scale=2.4), g, (x, y, z), (i * 7, i * -5, i * 31), r=0.3)


@prop('bush')
def _bush(g, leaf='#5bb052', **o):
    for x, z, s in ((0, 0.28, 0.66), (0.4, 0.2, 0.46), (-0.4, 0.22, 0.5)):
        box((s, s * 0.9, s * 0.85), mat(leaf, 0.9, noise=0.14, scale=3), g, (x, 0, z), (0, 0, x * 70), r=0.16)


@prop('streetlamp')
def _streetlamp(g, lit=False, **o):
    tube(0.2, 0.22, '#2d3442', g, (0, 0, 0.11), sides=8)
    tube(0.06, 2.9, '#2d3442', g, (0, 0, 1.5), sides=8)
    box((0.36, 0.36, 0.42), mat('#ffe2a0', glow=6.0 if lit else 1.0), g, (0, 0, 3.1), r=0.06)
    box((0.48, 0.48, 0.1), '#2d3442', g, (0, 0, 3.36), r=0.04)
    if lit:
        lamp((0, -0.35, 2.95), power=130, parent=g)


@prop('fence')
def _fence(g, length=3.0, color='#fffaf0', **o):
    n = int(length / 0.3)
    for i in range(n):
        box((0.17, 0.06, 0.8), color, g, ((i - (n - 1) / 2) * 0.3, 0, 0.42), r=0.028)
    for z in (0.28, 0.6):
        box((length, 0.05, 0.1), color, g, (0, 0.05, z), r=0.02)


@prop('bench')
def _bench(g, **o):
    wood = mat('#b9773f', 0.8, noise=0.12, scale=5)
    for i in range(3):
        box((1.7, 0.15, 0.06), wood, g, (0, -0.17 + i * 0.17, 0.48), r=0.02)
        box((1.7, 0.05, 0.14), wood, g, (0, 0.24, 0.64 + i * 0.18), r=0.02)
    for x in (-0.7, 0.7):
        box((0.08, 0.45, 0.48), '#2d3442', g, (x, 0, 0.24), r=0.02)
        box((0.08, 0.06, 0.65), '#2d3442', g, (x, 0.28, 0.8), r=0.02)


@prop('cloud')
def _cloud(g, **o):
    for x, z, s in ((0, 0, 2.2), (1.4, -0.2, 1.5), (-1.5, -0.2, 1.6), (0.6, 0.6, 1.4)):
        box((s * 1.3, s * 0.8, s * 0.7), mat('#ffffff', glow=0.95), g, (x, 0, z), r=0.3 * s)


@prop('bread')
def _bread(g, **o):
    c = mat('#d98f3e', 0.7, noise=0.1, scale=8)
    box((0.5, 0.23, 0.2), c, g, r=0.09)
    for i in range(3):
        box((0.05, 0.17, 0.03), '#f6d79b', g, ((i - 1) * 0.13, 0, 0.1), (0, 0, 24), r=0.012)


@prop('table')
def _table(g, w=1.5, d=0.8, h=0.75, color='#b9773f', **o):
    c = mat(color, 0.6, noise=0.12, scale=4)
    box((w, d, 0.09), c, g, (0, 0, h), r=0.03)
    for x in (-1, 1):
        for y in (-1, 1):
            box((0.1, 0.1, h), c, g, (x * (w / 2 - 0.12), y * (d / 2 - 0.12), h / 2), r=0.02)


@prop('sofa')
def _sofa(g, color='#d9674f', **o):
    box((2.1, 0.85, 0.36), color, g, (0, 0, 0.3), r=0.1)
    box((2.1, 0.28, 0.8), color, g, (0, 0.36, 0.62), r=0.11)
    for x in (-1, 1):
        box((0.28, 0.9, 0.58), color, g, (x * 1.03, 0, 0.42), r=0.1)
        box((0.86, 0.62, 0.16), '#f2a08b', g, (x * 0.45, -0.08, 0.53), r=0.06)


@prop('floorlamp')
def _floorlamp(g, lit=True, power=90, **o):
    tube(0.18, 0.05, '#2d3442', g, (0, 0, 0.03))
    tube(0.025, 1.6, '#2d3442', g, (0, 0, 0.8))
    tube(0.27, 0.36, mat('#ffd9a0', glow=2.2) if lit else '#e9d9bd', g, (0, 0, 1.7), top=0.17)
    if lit:
        lamp((0, -0.3, 1.6), power=power, parent=g)


@prop('!')
def _bang(g, color='#ffd23e', **o):
    """A big exclamation mark to put over a head."""
    for c, e, y in ((mat('#1b1520', 0.6), 0.045, 0.02), (mat(color, glow=1.0), 0.0, 0.0)):
        box((0.12 + e, 0.06, 0.34 + e), c, g, (0, y, 0.33), r=0.03, taper=0.65)
        box((0.12 + e, 0.06, 0.12 + e), c, g, (0, y, 0.06), r=0.03)


def make(name, at=(0, 0, 0), yaw=0, scale=1.0, **options):
    if name not in PROPS:
        raise ValueError('there is no prop %r (there are: %s). Add it with @prop(%r)' % (name, ', '.join(PROPS), name))
    g = empty('P_' + name, at=(*at, 0)[:3])
    g.rotation_euler.z, g.scale = math.radians(yaw), (scale,) * 3
    PROPS[name](g, **options)
    return g


# ---------------------------------------------------------------------- the sets that ship with the style
@place('street')
def _street(w, time='day'):
    """A street of houses. People walk on the sidewalk (y -1 to 1); the road is in front of it."""
    light(time)
    lit = time != 'day'
    ground()
    box((70, 4.4, 0.04), mat('#59606e', 0.95, noise=0.06, scale=3), at=(0, -4.1, -0.04), r=0)
    for i in range(-16, 17):
        box((1.0, 0.13, 0.02), '#f7f0dc', at=(i * 2.1, -4.1, -0.01), r=0)
    slab = mat('#d9cfbf', 0.95, noise=0.05, scale=2)
    for i in range(-22, 23):
        box((1.46, 3.1, 0.1), slab, at=(i * 1.5, 0.0, -0.05), r=0.02)
        box((1.46, 2.4, 0.1), slab, at=(i * 1.5, -7.7, -0.05), r=0.02)
    for y in (-1.72, -6.4):
        box((68, 0.24, 0.12), '#b8ac9a', at=(0, y, -0.04), r=0.03)
    looks = [('#f6cf8a', '#c9533c', '#2f7d8c'), ('#f2a7a0', '#6a5a8c', '#fff1cf'), ('#a9d8c4', '#b8573a', '#8a4a3a'), ('#f7e6c4', '#3f7fa8', '#d9483b'), ('#c5b5e8', '#7a4a6a', '#f2b632'), ('#f9b978', '#4f7d5a', '#37507a')]
    for i in range(-4, 5):
        wall, roof, door = looks[(i + 4) % len(looks)]
        house((i * 5.1 + 1.2, 3.2), 4.2, 3.0 + 0.5 * ((i * 7) % 3), wall, roof, door, lit=lit and i % 3 != 1, seed=i)
        make('tree', (i * 5.1 - 1.35, 2.5), yaw=i * 50, scale=0.85)
        make('bush', (i * 5.1 + 2.1, 2.55), yaw=i * 30, scale=0.8)
    for x in (-9.5, -3.2, 5.6, 11):
        make('streetlamp', (x, 1.55), lit=lit)
    backdrop(time)


def backdrop(time='day'):
    """Hills far away, all around, and stars at night."""
    r = rng('hills')
    green = {'day': '#6fb46a', 'sunset': '#8a7a5c', 'night': '#3f6a94'}[time]
    for i in range(16):
        a = i / 16 * 2 * math.pi
        ball((r.uniform(20, 32), r.uniform(20, 32), r.uniform(7, 14)), mat(green, 0.95), at=(math.sin(a) * 48, math.cos(a) * 48, -1))
    if time == 'night':
        for i in range(90):
            a, h = r.uniform(0, 6.28), r.uniform(0.25, 1.3)
            ball(r.uniform(0.12, 0.3), mat('#fff6d8', glow=2.0), at=(math.sin(a) * math.cos(h) * 70, math.cos(a) * math.cos(h) * 70, math.sin(h) * 70))


@place('room')
def _room(w, time='day', wall='#f0c987', floor='#b87a48', rug='#4f93b8', furniture=True):
    """A living room, open on the camera's side: 6.4 wide, from y -2.2 to y 2.4."""
    light(time, 0.75)
    lit = time != 'day'
    if lit:
        lamp((-0.2, -3.0, 3.0), '#ffd9ab', 330, 0.8)                   # the ceiling light, so faces read at night
    ground('#6f5a48')
    for i in range(16):
        box((0.39, 10, 0.06), mat(floor if i % 2 else floor, 0.6, noise=0.1 + 0.03 * (i % 3), scale=2.5), at=(-3.0 + i * 0.4, -2.6, -0.02), r=0.012)
    paint = mat(wall, 0.9)
    # the back wall, around a real window that shows the sky
    box((1.9, 0.15, 5), paint, at=(-2.25, 2.4, 2.5), r=0)
    box((3.1, 0.15, 5), paint, at=(1.65, 2.4, 2.5), r=0)
    box((1.4, 0.15, 1.1), paint, at=(-0.6, 2.4, 0.55), r=0)
    box((1.4, 0.15, 2.5), paint, at=(-0.6, 2.4, 3.75), r=0)
    for x in (-3.2, 3.2):
        w.wall(box((0.15, 10, 5), paint, at=(x, -2.6, 2.5), r=0), (-x, 0))
    box((6.4, 0.06, 0.18), '#fffaf0', at=(0, 2.3, 0.09), r=0.02)
    for a in ((1.56, 0.12, 0.1, -0.6, 2.5), (1.56, 0.12, 0.1, -0.6, 1.1), (0.1, 0.12, 1.5, -1.3, 1.8), (0.1, 0.12, 1.5, 0.1, 1.8), (0.06, 0.08, 1.4, -0.6, 1.8), (1.4, 0.08, 0.06, -0.6, 1.8)):
        box(a[:3], '#fffaf0', at=(a[3], 2.33, a[4]), r=0.015)
    for x in (-1.55, 0.35):
        for i in range(3):
            box((0.16, 0.12, 1.9), mat('#d9534f', 0.9), at=(x + (i - 1) * 0.14, 2.24 + 0.03 * (i % 2), 1.75), r=0.05)
    for x, z, c in ((1.3, 2.1, '#6fb7d6'), (2.2, 1.9, '#f2b632')):
        box((0.7, 0.06, 0.56), '#8a5a38', at=(x, 2.3, z), r=0.02)
        box((0.58, 0.03, 0.44), c, at=(x, 2.265, z), r=0.005)
        flat([(-0.28, -0.2), (0.28, -0.2), (0.08, 0.1)], mat('#4fa64a'), at=(x, 2.245, z))
    if furniture:
        box((3.0, 2.0, 0.03), mat(rug, 0.95), at=(0, -0.2, 0.02), r=0.012)
        box((2.6, 1.6, 0.032), mat('#f6ead2', 0.95), at=(0, -0.2, 0.024), r=0.012)
        make('sofa', (1.5, 1.6))
        make('floorlamp', (-2.6, 1.8), lit=lit)
        make('table', (-2.3, 0.7), yaw=90, w=1.1, d=0.6, h=0.6)
