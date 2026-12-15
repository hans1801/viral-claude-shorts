"""The characters: original toy-block people built from a short description (skin, hair, clothes, extras).

    character('nico', skin='#d99a6c', hair=('messy', '#3a2219'), top=('hoodie', '#f58a1f', '#fff1cf'), legs='#34568f', shoes='#e9e6e0')

Blocks (head, torso, arms and legs in two pieces, mitten hands, shoes) that turn at the neck, shoulders, elbows, hips and knees. The clothes are
painted on the blocks and the face is a simple drawing. Everything is generated: no files, no borrowed clothes, hair or faces.
"""
import math

import bpy

from kit import arc, ball, box, empty, flat, mat, obj, oval, paint, rng, tube

CAST = {}
U = 0.38                                             # the side of an arm or a leg: everything is measured with it
HIP = 2 * U                                          # how high the hips are: the legs are one piece
ARM = 1.5 * U                                        # from the shoulder to the hand
ELBOW = 0.6 * U                                      # from the shoulder to the elbow
KNEE = U                                             # from the hip to the knee
HAND = 0.34 * U                                      # how long the hand is
A, B, C = 0.255, 0.24, 0.24                          # half the width, depth and height of the head
HEAD_W, HEAD_D, HEAD_H = 2 * A, 2 * B, 2 * C


def character(name, **spec):
    """Adds a character (or changes one that ships with the style). See the keys in Body."""
    CAST[name] = {**CAST.get(name, {}), **spec}
    return name


# the town's people. The hero first
character('nico', skin='#dc9f72', hair=('messy', '#3b2318'), top=('hoodie', '#f2801c', '#fff1cf'), legs='#2f5288', shoes='#e2453c')
character('lola', skin='#f6cda8', hair=('bob', '#7d3fc0'), top=('overall', '#fbf3e2', '#e0446c'), legs='#e0446c', shoes='#4a2d6b', lashes=True)
character('beto', skin='#f0c096', hair=('sides', '#b9b4ae'), top=('suit', '#26332f', '#f6efe0'), legs='#26332f', shoes='#17120f', extra=['tophat', 'mustache', 'sash'])
character('rosa', skin='#a9683f', hair=('bun', '#8d8580'), top=('apron', '#3fa3b8', '#fffaf0'), legs='#37606e', shoes='#c6533d', lashes=True)
character('teo', skin='#f8d5b2', hair=('spikes', '#d9622b'), top=('stripes', '#2f9a50', '#eaf6d8'), legs='#5b4a3a', shoes='#2f3640', extra=['glasses'], height=0.86)
character('maya', skin='#7c4a2f', hair=('puffs', '#20161a'), top=('dress', '#ffc928', '#ff7a59'), legs='#7c4a2f', shoes='#ff7a59', lashes=True, height=0.82)
character('gus', skin='#e8b48c', hair=('flat', '#5c3b28'), top=('vest', '#c9d8e4', '#b0372f'), legs='#46505c', shoes='#6b4226', extra=['beard', 'beanie'], height=1.05)
character('ines', skin='#f5c9a0', hair=('long', '#e0ab45'), top=('jacket', '#f7f2ea', '#2f62c9'), legs='#2c3350', shoes='#d94f4f', lashes=True)

FACES = {
    # eyes: dot, round, half, shut or joy; pupil: its size; brow: (height, tilt; + = angry, - = worried) or None; mouth: one of the mouths
    'calm':     dict(eyes='dot', mouth='smile'),
    'happy':    dict(eyes='dot', mouth='grin'),
    'laugh':    dict(eyes='joy', mouth='grin'),
    'sly':      dict(eyes='half', pupil=1.0, brow=(-0.012, 10), mouth='smirk'),
    'surprise': dict(eyes='round', pupil=0.85, brow=(0.03, -6), mouth='o'),
    'scared':   dict(eyes='round', pupil=0.5, brow=(0.026, -20), mouth='scream'),
    'worried':  dict(eyes='round', pupil=0.95, brow=(0.012, -18), mouth='wavy'),
    'sad':      dict(eyes='half', pupil=1.15, brow=(0.012, -22), mouth='frown'),
    'angry':    dict(eyes='half', pupil=0.9, brow=(-0.022, 20), mouth='teeth'),
    'bored':    dict(eyes='half', pupil=1.0, brow=(-0.005, 0), mouth='line'),
    'sleepy':   dict(eyes='shut', mouth='line'),
}


# ---------------------------------------------------------------------- the head and what follows its shape
def on_head(az, polar, off=0.0):
    """A point on the head: az 0 = the face, 90 = the character's left, 180 = the back; polar 0 = the crown, 180 = the chin."""
    a, p = math.radians(az), math.radians(polar)
    x, y, z = math.sin(p) * math.sin(a), -math.sin(p) * math.cos(a), math.cos(p)
    r = (abs(x / (A + off)) ** 4 + abs(y / (B + off)) ** 4 + abs(z / (C + off)) ** 4) ** -0.25
    return x * r, y * r, z * r + C


def _mesh(name, verts, faces, smooth):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    for p in me.polygons:
        p.use_smooth = smooth
    return me


def shell(m, parent, ends, off=0.0, start=0.0, n=48, rings=14, name='shell'):
    """The head's surface from the crown (or from the polar angle start) down to the height ends(az). It makes the head, hair and hats."""
    v, f = [], []
    for i in range(n):
        az = 360 * i / n
        low = ends(az)
        last = start
        while last < 180 and on_head(az, last + 1, off)[2] > low:
            last += 1
        v += [on_head(az, start + (last - start) * k / rings, off) for k in range(rings + 1)]
    for i in range(n):
        for k in range(rings):
            a, b = i * (rings + 1) + k, ((i + 1) % n) * (rings + 1) + k
            f.append((a, a + 1, b + 1, b))
    return obj(_mesh(name, v, f, True), m, parent)


def locks(colors, parent, ends, seed, n=26, width=0.13, thick=0.045, off=0.03, flick=0.03, rough=0.04, layers=2):
    """Hair made of pointed locks that fall from the crown to the height ends(az). flick: how much the tips open."""
    r = rng('hair', seed)
    sets = {c: ([], []) for c in colors}
    for layer in range(layers):
        for i in range(n):
            az = 360 * (i + 0.5 * layer + r.uniform(-0.25, 0.25)) / n
            low = ends(az) + r.uniform(-rough, rough) + layer * 0.07
            o = off + 0.022 * layer + r.uniform(0, 0.012)
            path = []
            for q in range(8 + int(r.uniform(0, 14)), 92, 4):
                p = on_head(az + 5 * math.sin(q * 0.05 + i), q, o)
                if p[2] < low:
                    break
                path.append(p)
            while path[-1][2] - 0.05 > low:                       # below the widest part it hangs, in front of or behind the shoulders
                x, y, z = path[-1]
                z -= 0.05
                if z < 0.05:
                    y = min(y, -U / 2 - 0.03) if math.cos(math.radians(az)) > 0.35 else max(y, U / 2 + 0.035)
                path.append((x * 0.995, y, z))
            m = len(path)
            if m < 3:
                continue
            v, f = sets[colors[(i + layer) % len(colors)]]
            side = (math.cos(math.radians(az)), math.sin(math.radians(az)))
            out = (math.sin(math.radians(az)), -math.cos(math.radians(az)))
            w = width * r.uniform(0.8, 1.2)
            base = len(v)
            for k, (x, y, z) in enumerate(path):
                u = k / (m - 1)
                a = w / 2 * min(1, 0.35 + 2.2 * u) * (1 - u ** 4) + 0.002
                t = thick * (1 - 0.7 * u ** 3)
                g = flick * u ** 3
                x, y = x + out[0] * g, y + out[1] * g
                up = t * max(0, 1 - 2.4 * u)                          # on top of the head "outwards" is up
                v += [(x - side[0] * a, y - side[1] * a, z), (x + out[0] * t, y + out[1] * t, z + up), (x + side[0] * a, y + side[1] * a, z), (x - out[0] * 0.02, y - out[1] * 0.02, z)]
            for k in range(m - 1):
                for j in range(4):
                    a, b = base + k * 4 + j, base + k * 4 + (j + 1) % 4
                    f.append((a, a + 4, b + 4, b))
            f += [(base + 3, base + 2, base + 1, base), tuple(base + (m - 1) * 4 + j for j in range(4))]
    for c, (v, f) in sets.items():
        obj(_mesh('locks', v, f, False), mat(c, 0.6), parent)


def shade(c, k):
    """The same color, darker (k < 1) or lighter (k > 1)."""
    v = [int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(max(0, min(255, round(x * k))) for x in v)


def line(front, side, back):
    """Where the hair ends around the head: heights in front, at the ears and behind."""
    marks = [(0, front), (48, front), (72, side), (115, side), (150, back), (180, back)]

    def at(az):
        d = abs((az + 180) % 360 - 180)
        for (a, x), (b, y) in zip(marks, marks[1:]):
            if d <= b:
                return x + (y - x) * (d - a) / (b - a)
        return back
    return at


def band_at(bands, high, z):
    """The color of painted bands at the height z from the bottom of the block."""
    now = bands[0][1]
    for pos, c, _ in sorted(bands):
        if pos * high <= z + 1e-6:
            now = c
    return now


def cut(bands, high, z0, z1):
    """The bands of the piece between the heights z0 and z1 (from the bottom) of a block this high."""
    first = [b for b in sorted(bands) if b[0] * high <= z0 + 1e-6][-1:] or sorted(bands)[:1]
    return [(0.0, first[0][1], first[0][2])] + [((p * high - z0) / (z1 - z0), c, k) for p, c, k in sorted(bands) if z0 < p * high < z1]


def limb(bands, high, top, z_top, z_joint, joint, z_end):
    """An arm or a leg in two blocks that turn at a joint (elbow or knee), with a ball inside that fills the gap when it bends.
    top: the shoulder or hip; z_top and z_joint are heights on it; z_end is the far end, on the joint. bands: painted over the whole limb."""
    lap = 0.12 * U                                                    # each block goes a bit past the joint
    bottom = z_joint + z_end                                          # the far end, on the shoulder or hip
    h = lambda z: z - (z_top - high)                                  # height from the bottom of the whole limb
    a0, a1 = z_joint - lap, z_top
    box((U - 0.006, U - 0.004, a1 - a0), paint(cut(bands, high, h(a0), h(a1)), a1 - a0), top, (0, 0, (a0 + a1) / 2), r=0.03)
    b0, b1 = bottom, z_joint + lap
    box((U - 0.008, U - 0.006, b1 - b0), paint(cut(bands, high, h(b0), h(b1)), b1 - b0), joint, (0, 0, (b0 + b1) / 2 - z_joint), r=0.03)
    ball(U - 0.016, mat(shade(band_at(bands, high, h(z_joint)), 0.9), 0.85), joint)


class Body:
    """The objects of one character. Actor (actor.py) moves the joints in J and calls face()."""

    def __init__(self, name, spec, uid):
        self.name, self.spec = name, spec
        s = spec
        self.root = empty('A_%s' % uid)
        self.size = s.get('height', 1.0)
        J = self.J = {}
        skin = s['skin']
        kind, c1, c2 = (*s['top'], '#ffffff')[:3]
        legs, shoes = s['legs'], s['shoes']
        J['body'] = empty('body', self.root)                       # bounces, leans and squashes
        J['hips'] = empty('hips', J['body'], (0, 0, HIP))
        sole = '#f7f4ee' if shoes.lower() != '#f7f4ee' else '#b9b4ae'
        bare = kind == 'dress'
        leg = [(0, sole, 0), (0.06, shoes, 1), (0.2, '#fbf7ee' if bare else shade(legs, 0.72), 1), (0.34 if bare else 0.235, legs, 0 if bare else 1)]
        if bare:
            leg.append((0.8, c1, 1))
        for side, k in ((1, 'l'), (-1, 'r')):                      # facing -Y, the character's left hand is at +X
            hip = J['hip_' + k] = empty('hip', J['hips'], (side * U / 2, 0, 0))
            knee = J['kn_' + k] = empty('knee', hip, (0, 0, -KNEE))
            limb(leg, HIP, hip, 0, -KNEE, knee, -(HIP - KNEE))
            f = -U / 2 - 0.002
            if not bare and kind not in ('suit', 'overall'):                                              # seam and pocket of the trousers
                flat([(-0.004, 0), (0.004, 0), (0.004, 0.27), (-0.004, 0.27)], shade(legs, 1.35), hip, (side * 0.165, f, -0.33))
                flat(arc(0.13, 0.05, 0.009), shade(legs, 1.35), hip, (side * 0.11, f, -0.1), (0, side * 24, 0))
            # the shoe: a block a bit longer than the leg, so the toes stick out in front
            low, sy, sz = -(HIP - KNEE), U + 0.07, 0.165
            box((U + 0.012, sy, sz), mat(shoes, 0.7), knee, (0, -0.035, low + sz / 2), r=0.045)
            box((U + 0.02, sy + 0.01, 0.045), mat(sole, 0.7), knee, (0, -0.035, low + 0.0225), r=0.018)
            f = -0.035 - sy / 2 - 0.006
            flat(oval(0.26, 0.12, a0=0, a1=180), sole, knee, (0, f, low + 0.045))                       # the toe cap
            for i in range(2):
                flat([(-0.07, 0), (0.07, 0), (0.07, 0.013), (-0.07, 0.013)], sole, knee, (0, f + 0.012, low + 0.1 + i * 0.024))
        t = J['waist'] = empty('waist', J['hips'], (0, 0, 0))
        self._clothes(t, kind, c1, c2, skin, legs)
        sleeve = c2 if kind == 'jacket' else c1
        if kind in ('tee', 'stripes', 'overall', 'dress'):          # short sleeves
            arm = [(0, skin, 0), (0.52, shade(sleeve, 0.8), 1), (0.55, sleeve, 1)]
        else:
            arm = [(0, skin, 0), (0.14, c2 if kind == 'suit' else shade(sleeve, 0.78), 1), (0.2, sleeve, 1)]
        if kind == 'stripes':
            arm += [(0.66, c2, 1), (0.77, sleeve, 1), (0.88, c2, 1)]
        for side, k in ((1, 'l'), (-1, 'r')):
            sh = J['sh_' + k] = empty('shoulder', t, (side * 1.5 * U, 0, 1.5 * U))
            el = J['el_' + k] = empty('elbow', sh, (0, 0, -ELBOW))
            el.rotation_mode = 'QUATERNION'                           # actor.py sets it: the bend, then turned around the upper arm
            hand = HAND + 0.02                                       # the sleeve ends where the hand starts
            limb(arm, 2 * U, sh, U / 2, -ELBOW, el, -(ARM - ELBOW) + hand)
            cuff = band_at(arm, 2 * U, hand)
            if cuff != skin:
                box((U + 0.014, U + 0.012, 0.075), mat(shade(cuff, 0.82), 0.9), el, (0, 0, -(ARM - ELBOW) + hand + 0.03), r=0.025)
            # the hand: a rounded mitten with a thumb on the inside
            m = mat(skin, 0.6)
            box((U * 0.84, U * 0.8, HAND), m, el, (0, 0, -(ARM - ELBOW) + HAND / 2), r=0.05)
            box((0.085, 0.1, 0.13), m, el, (-side * U * 0.42, -0.05, -(ARM - ELBOW) + HAND * 0.62), (0, side * 18, 0), r=0.035)
            J['hand_' + k] = empty('hand', el, (0, 0, -(ARM - ELBOW)))
        h = J['head'] = empty('head', t, (0, 0, 2 * U))
        shell(mat(skin, 0.6), h, lambda az: -1, rings=26, name='head')
        self._hair(h, *s['hair'])
        self._face(h, s)
        for e in s.get('extra', []):
            if e in EXTRAS:
                EXTRAS[e](self, h, t)
            else:
                raise ValueError('unknown extra %r for %s (there are: %s)' % (e, name, ', '.join(EXTRAS)))
        for o in h.children_recursive:                              # hair and hats don't darken the face
            o.visible_shadow = o.name.startswith('head')

    # ------------------------------------------------------------------ clothes: painted on the torso (0.76 wide and tall, 0.38 deep)
    def _clothes(self, t, kind, a, b, skin, legs):
        w = h = 2 * U
        y = [-U / 2 - 0.002]

        def draw(pts, c, x=0.0, z=0.0, turn=0.0):                   # each drawing goes a hair in front of the last one
            y[0] -= 0.0007
            return flat(pts, mat(c, 0.85), t, (x, y[0], z), (0, turn, 0))
        rect = lambda p, q: [(-p / 2, -q / 2), (p / 2, -q / 2), (p / 2, q / 2), (-p / 2, q / 2)]
        torso = lambda bands: box((w, U, h), paint(bands, h), t, (0, 0, h / 2), r=0.04)
        dark, lite = shade(a, 0.72), shade(a, 1.14)
        neck = lambda c=skin, d=0.15: draw(oval(0.3, d, a0=180, a1=360), c, 0, h - 0.012)
        if kind == 'hoodie':
            torso([(0, dark, 1), (0.075, a, 1)])
            draw([(-0.2, 0), (0.2, 0), (0.2, 0.07), (0.13, 0.2), (-0.13, 0.2), (-0.2, 0.07)], dark, 0, 0.085)
            draw([(-0.188, 0.01), (0.188, 0.01), (0.188, 0.068), (0.124, 0.19), (-0.124, 0.19), (-0.188, 0.068)], lite, 0, 0.085)
            draw(oval(0.42, 0.25, a0=180, a1=360), dark, 0, h - 0.012)
            draw(oval(0.3, 0.16, a0=180, a1=360), b, 0, h - 0.012)
            for x in (-0.085, 0.085):
                draw(rect(0.02, 0.2), b, x, h - 0.2)
                draw(rect(0.028, 0.03), shade(b, 0.7), x, h - 0.3)
            box((0.62, 0.1, 0.2), mat(dark, 0.9), t, (0, U / 2 + 0.02, h - 0.1), r=0.045)
        elif kind == 'stripes':
            torso([(0, a, 1)] + [(0.1 + 0.11 * i, b if i % 2 == 0 else a, 1) for i in range(8)])
            neck()
        elif kind == 'overall':
            torso([(0, b, 1), (0.3, a, 1)])
            neck()
            draw(rect(0.46, 0.33), b, 0, 0.37)
            for x in (-0.19, 0.19):
                draw(rect(0.08, 0.3), b, x, h - 0.15)
                draw(oval(0.055, 0.055), '#ffd257', x, 0.49)
            draw(rect(0.22, 0.15), shade(b, 0.74), 0, 0.37)
            draw(rect(0.2, 0.13), shade(b, 1.1), 0, 0.368)
        elif kind == 'suit':
            torso([(0, a, 1)])
            draw([(0, 0), (0.17, 0.43), (-0.17, 0.43)], b, 0, h - 0.44)
            draw([(0, 0), (0.045, 0.07), (0.025, 0.31), (-0.025, 0.31), (-0.045, 0.07)], '#b5302c', 0, h - 0.38)
            for x in (-1, 1):
                draw([(0, 0), (x * 0.17, 0.43), (x * 0.25, 0.4), (x * 0.2, 0.26), (x * 0.24, 0.22)], shade(a, 1.5), 0, h - 0.44)
            for i in range(2):
                draw(oval(0.035, 0.035), '#ffd257', 0, 0.24 - i * 0.12)
        elif kind == 'apron':
            torso([(0, a, 1)])
            neck()
            draw(rect(0.5, 0.56), shade(b, 0.86), 0, 0.28)
            draw(rect(0.48, 0.55), b, 0, 0.28)
            for x in (-0.19, 0.19):
                draw(rect(0.06, 0.22), b, x, h - 0.11)
            draw(rect(0.26, 0.15), shade(b, 0.8), 0, 0.2)
            draw(rect(0.24, 0.13), '#ffffff', 0, 0.2)
        elif kind == 'dress':
            torso([(0, a, 1), (0.2, b, 1), (0.28, a, 1)])
            neck()
            for x, z in ((-0.26, 0.5), (-0.1, 0.42), (0.1, 0.5), (0.27, 0.4), (-0.25, 0.31), (0.05, 0.3), (-0.2, 0.08), (0.02, 0.06), (0.24, 0.09)):
                draw(oval(0.06, 0.06), b, x, z)
        elif kind in ('vest', 'jacket'):
            torso([(0, shade(b, 0.8), 1), (0.07, b, 1)])
            draw(rect(0.24, h - 0.02), a, 0, h / 2)
            draw(oval(0.22, 0.12, a0=180, a1=360), skin, 0, h - 0.012)
            for x in (-1, 1):
                draw([(x * 0.11, 0), (x * 0.25, 0), (x * 0.11, -0.22)], shade(b, 1.22), 0, h - 0.012)
                draw(rect(0.012, h - 0.04), shade(b, 0.65), x * 0.125, h / 2)
                draw(rect(0.15, 0.018), shade(b, 0.6), x * 0.25, 0.23, x * -14)
        else:
            torso([(0, a, 1)])                                       # 'tee': plain, with a band across the chest
            neck()
            draw(rect(w - 0.04, 0.1), b, 0, 0.42)

    # ------------------------------------------------------------------ hair
    def _hair(self, h, kind, c):
        tones = [c, shade(c, 0.82), shade(c, 1.16)]
        cap = lambda e, off=0.022: shell(mat(shade(c, 0.75), 0.8), h, lambda az: e(az) + 0.05, off)
        hat = {'beanie', 'tophat', 'cap'} & set(self.spec.get('extra', []))
        if kind in ('messy', 'spikes', 'bob', 'long', 'flat', 'bun', 'puffs', 'curls'):
            e = {'messy': line(0.36, 0.22, 0.1), 'spikes': line(0.37, 0.28, 0.16), 'bob': line(0.365, 0.03, 0.0), 'long': line(0.375, -0.02, -0.42),
                 'flat': line(0.385, 0.27, 0.13), 'bun': line(0.385, 0.26, 0.12), 'puffs': line(0.39, 0.27, 0.14), 'curls': line(0.38, 0.22, 0.1)}[kind]
            cap(e)
        if hat and kind in ('messy', 'spikes', 'flat', 'curls'):
            locks(tones, h, e, self.name, off=0.012, thick=0.02, layers=1, rough=0.03)
        elif kind == 'messy':
            locks(tones, h, e, self.name, n=22, width=0.15, thick=0.06, flick=0.06, rough=0.05, layers=3)
        elif kind == 'spikes':
            locks(tones, h, e, self.name, n=17, width=0.17, thick=0.07, flick=0.13, rough=0.04, layers=3)
        elif kind == 'bob':
            locks(tones, h, e, self.name, n=30, width=0.12, flick=-0.01, rough=0.015)
        elif kind == 'long':
            locks(tones, h, e, self.name, n=32, width=0.12, flick=0.01, rough=0.04)
        elif kind in ('flat', 'bun', 'puffs'):
            locks(tones, h, e, self.name, n=30, width=0.1, thick=0.028, off=0.016, flick=0.0, rough=0.02)
            r = rng('tuft', self.name)
            spots = {'bun': [(0, 0.06, HEAD_H + 0.11)], 'puffs': [(-0.25, 0.04, HEAD_H + 0.05), (0.25, 0.04, HEAD_H + 0.05)]}.get(kind, [])
            for x, y, z in spots:
                for i in range(16):
                    a, q = i * 2.4, math.acos(1 - 2 * (i + 0.5) / 16)
                    box((0.11, 0.11, 0.11), tones[i % 3], h, (x + 0.085 * math.sin(q) * math.cos(a), y + 0.085 * math.sin(q) * math.sin(a), z + 0.08 * math.cos(q)),
                        (r.uniform(0, 90), r.uniform(0, 90), 0), r=0.025)
        elif kind == 'curls':
            r = rng('curls', self.name)
            for q, n in ((8, 4), (32, 10), (52, 16), (70, 20), (86, 22), (100, 22), (114, 22)):
                for i in range(n):
                    az = 360 * (i + r.random() * 0.5) / n
                    p = on_head(az, q, 0.045)
                    if p[2] > e(az):
                        box((0.1, 0.1, 0.1), tones[(i + q) % 3], h, p, (r.uniform(0, 90), r.uniform(0, 90), r.uniform(0, 90)), r=0.026)
        elif kind == 'sides':
            shell(mat(c, 0.8), h, lambda az: 0.2 if 62 < az < 298 else 0.37, 0.016, start=52)
        elif kind != 'none':
            raise ValueError('unknown hair %r' % kind)

    # ------------------------------------------------------------------ face: a drawing that changes all at once
    def _face(self, h, s):
        F = self.F = empty('face', h, (0, -B - 0.003, 0))
        ink, white = mat('#15110f', 0.6), mat('#ffffff', 0.5)
        self.eyes, self.pupils, self.brows = {k: [] for k in ('dot', 'round', 'half', 'shut', 'joy')}, [], []
        for x in (0.088, -0.088):
            o = math.copysign(1, x)

            def eye(kind):
                e = empty('eye_' + kind, F, (x, 0, 0.268))
                self.eyes[kind].append(e)
                if s.get('lashes') and kind != 'joy':
                    z = {'dot': 0.034, 'round': 0.062, 'half': 0.012, 'shut': -0.012}[kind]
                    for i in (0, 1):
                        flat([(-0.007, 0), (0.007, 0), (0, 0.04)], ink, e, (o * ((0.008 if kind == 'dot' else 0.038) + i * 0.013), 0.0004, z - i * 0.016), (0, o * (34 + 24 * i), 0))
                return e
            flat(oval(0.042, 0.1), ink, eye('dot'))
            for kind, a0 in (('round', 0), ('half', 180)):
                e = eye(kind)
                flat(oval(0.158, 0.158, a0=a0, a1=360), ink, e, (0, 0, 0.018 if a0 else 0))
                flat(oval(0.134, 0.134, a0=a0, a1=360), white, e, (0, -0.0012, 0.01 if a0 else 0))
                if a0:
                    flat([(-0.086, 0), (0.086, 0), (0.086, 0.016), (-0.086, 0.016)], ink, e, (0, -0.0036, 0.006))
                p = flat(oval(0.05, 0.05), ink, e, (0, -0.0024, 0))
                self.pupils.append((p, -0.024 if a0 else 0.0, kind))
            flat(arc(0.105, 0.018, 0.016), ink, eye('shut'))
            flat(arc(0.105, -0.05, 0.018), ink, eye('joy'))
            b = flat([(-0.06, -0.008), (0.06, -0.008), (0.06, 0.008), (-0.06, 0.008)], mat(s.get('brows', '#15110f'), 0.6), F, (x, -0.003, 0.365))
            self.brows.append((b, o))
        m = self.mouths = {}
        red, tongue = mat('#6b1a1f', 0.6), mat('#e8626c', 0.6)

        def mouth(name, *parts):
            e = empty('mouth_' + name, F, (0, 0, 0.125))
            for i, (pts, c, dx, dz) in enumerate(parts):
                flat(pts, c, e, (dx, -0.0012 * i, dz))
            m[name] = e
        mouth('smile', (arc(0.19, 0.062, 0.015), ink, 0, 0.01))
        mouth('smirk', (arc(0.12, 0.026, 0.015), ink, 0.03, 0))
        mouth('frown', (arc(0.13, -0.04, 0.015), ink, 0, 0))
        mouth('line', (arc(0.1, 0.002, 0.014), ink, 0, 0))
        mouth('wavy', (arc(0.052, -0.02, 0.013), ink, -0.045, 0), (arc(0.052, 0.02, 0.013), ink, 0.0, 0.0), (arc(0.052, -0.02, 0.013), ink, 0.045, 0))
        mouth('grin', (oval(0.2, 0.18, a0=180, a1=360), ink, 0, 0.055), (oval(0.174, 0.152, a0=180, a1=360), red, 0, 0.045), (oval(0.1, 0.05, a0=180, a1=360), tongue, 0, 0.0),
              ([(-0.084, 0), (0.084, 0), (0.078, -0.026), (-0.078, -0.026)], white, 0, 0.045))
        mouth('o', (oval(0.07, 0.082), ink, 0, 0), (oval(0.044, 0.054), red, 0, 0))
        mouth('scream', (oval(0.135, 0.125), ink, 0, 0), (oval(0.11, 0.1), red, 0, 0), (oval(0.07, 0.034), tongue, 0, -0.028))
        mouth('teeth', ([(-0.08, -0.03), (0.08, -0.03), (0.08, 0.03), (-0.08, 0.03)], ink, 0, 0), ([(-0.07, -0.02), (0.07, -0.02), (0.07, 0.02), (-0.07, 0.02)], white, 0, 0),
              *[([(-0.0025, -0.02), (0.0025, -0.02), (0.0025, 0.02), (-0.0025, 0.02)], ink, i * 0.035, 0) for i in (-1, 0, 1)])
        mouth('talk', (oval(0.12, 0.1), ink, 0, 0), (oval(0.096, 0.078), red, 0, 0), (oval(0.06, 0.028), tongue, 0, -0.02))

    def face(self, eyes, mouth, pupil=1.0, brow=None, look=(0, 0), blink=False, open_=None, k=1.0):
        """Sets the face. k: the little pop when it changes. open_: how open the talking mouth is (None = not talking)."""
        kind = 'shut' if blink and eyes != 'joy' else eyes
        off = (1e-4,) * 3
        for name, pair in self.eyes.items():
            for e in pair:
                e.scale = (k, 1, k) if name == kind else off
                if name == 'dot':
                    e.delta_location.x, e.delta_location.z = look[0] * 0.016, look[1] * 0.012
        for p, z, _ in self.pupils:
            p.location.x, p.location.z = look[0] * 0.036, z + look[1] * (0.034 if z == 0 else 0.008)
            p.scale = (pupil, 1, pupil)
        for b, side in self.brows:
            b.scale = off if brow is None else (1, 1, 1)
            if brow:
                b.location.z = 0.374 + brow[0] - (0.052 if eyes == 'half' else 0)
                b.rotation_euler.y = math.radians(-brow[1] * side)
        show = 'talk' if open_ is not None and open_ > 0.12 else mouth
        for name, o in self.mouths.items():
            o.scale = off if name != show else (k, 1, k) if show != 'talk' else (0.75 + 0.3 * open_, 1, 0.35 + 0.85 * open_)


# ---------------------------------------------------------------------- extras: anything worn. Add yours with @extra('name')
# head: z goes from 0 (chin) to 0.48 (crown) and the face is at y = -0.24.   torso: z from 0 to 0.76, its front at y = -0.19
EXTRAS = {}


def extra(name):
    def add(fn):
        EXTRAS[name] = fn
        return fn
    return add


@extra('glasses')
def _glasses(b, head, torso):
    m = mat('#20242e', 0.4)
    for x in (-1, 1):
        ring = empty('lens', head, (x * 0.092, -B - 0.022, 0.268))
        for i in range(20):
            a = i * 18
            box((0.034, 0.016, 0.016), m, ring, (0.092 * math.cos(math.radians(a)), 0, 0.092 * math.sin(math.radians(a))), (0, 90 - a, 0), r=0.004)
        box((0.016, 0.26, 0.016), m, head, (x * (A + 0.012), -0.12, 0.28), r=0.004)
        box((0.08, 0.016, 0.016), m, head, (x * 0.222, -B - 0.012, 0.28), (0, 0, x * 18), r=0.004)


@extra('mustache')
def _mustache(b, head, torso):
    c = b.spec['hair'][1]
    for x in (-1, 1):
        box((0.12, 0.035, 0.045), c, head, (x * 0.055, -B - 0.012, 0.178), (0, x * 15, 0), r=0.014)


@extra('beard')
def _beard(b, head, torso):
    c = b.spec['hair'][1]
    r = rng('beard', b.name)
    for i in range(30):
        az = -104 + 208 * i / 29
        for z in (0.0, 0.06, 0.12, 0.18):
            if z > 0.06 and abs(az) < 38:
                continue
            p = on_head(az, 90, 0.012)
            box((0.075, 0.05, 0.09), shade(c, r.uniform(0.82, 1.12)), head, (p[0], p[1], z), (r.uniform(-12, 12), r.uniform(-12, 12), az), r=0.015)
    for x in (-1, 1):
        box((0.1, 0.03, 0.035), c, head, (x * 0.05, -B - 0.01, 0.185), (0, x * 12, 0), r=0.01)


@extra('tophat')
def _tophat(b, head, torso):
    m = mat('#1d2624', 0.7)
    tube(0.4, 0.035, m, head, (0, 0, 0.45), sides=32)
    tube(0.265, 0.4, m, head, (0, 0, 0.65), top=0.275, sides=32)
    tube(0.272, 0.07, '#d9a521', head, (0, 0, 0.505), sides=32)


@extra('beanie')
def _beanie(b, head, torso):
    c = b.spec.get('cap', '#2f7d8c')
    shell(mat(c, 0.95), head, lambda az: 0.36, 0.06)
    for i in range(44):                                             # the ribbed edge
        az = i * 360 / 44
        box((0.042, 0.04, 0.11), shade(c, 0.8), head, on_head(az, 62, 0.066)[:2] + (0.39,), (0, 0, az), r=0.015)
    ball(0.14, shade(c, 1.35), head, (0, 0, HEAD_H + 0.09))


@extra('cap')
def _cap(b, head, torso):
    c = b.spec.get('cap', '#e0443e')
    shell(mat(c, 0.85), head, lambda az: 0.36, 0.045)
    n = 18
    edge = [(0.25 * math.cos(math.pi * i / n), -0.17 - 0.3 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    v = [(x, y, 0.385 - 0.25 * (abs(y) - 0.17) * 0.5) for x, y in edge] + [(x, y, 0.36 - 0.25 * (abs(y) - 0.17) * 0.5) for x, y in edge]
    f = [tuple(range(n, -1, -1)), tuple(range(n + 1, 2 * n + 2))] + [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]
    obj(_mesh('visor', v, f, False), mat(shade(c, 0.85), 0.85), head)


@extra('sash')
def _sash(b, head, torso):
    box((0.11, 0.012, 0.98), '#e8b12c', torso, (0, -U / 2 - 0.016, U), (0, 44, 0), r=0.004)
    tube(0.06, 0.02, '#d8453c', torso, (0.2, -U / 2 - 0.03, 0.18), (90, 0, 0), sides=16)


@extra('backpack')
def _backpack(b, head, torso):
    c = b.spec.get('backpack', '#d9483b')
    box((0.54, 0.22, 0.56), mat(c, 0.9), torso, (0, U / 2 + 0.11, 0.4), r=0.05)
    box((0.4, 0.07, 0.24), shade(c, 0.8), torso, (0, U / 2 + 0.24, 0.28), r=0.025)
    for x in (-0.26, 0.26):
        box((0.07, 0.014, 0.6), shade(c, 0.8), torso, (x, -U / 2 - 0.012, 0.46), r=0.004)
        box((0.07, U + 0.03, 0.014), shade(c, 0.8), torso, (x, 0, 2 * U + 0.004), r=0.004)
