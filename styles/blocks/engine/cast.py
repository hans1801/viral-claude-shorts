"""The characters: original block people built from a short description (skin, hair, clothes, extras).

    character('nico', skin='#c98a5e', hair=('curls', '#2c1d18'), top=('hoodie', '#ff9d1e', '#fff3d6'), legs='#2f5fa8', shoes='#f4f1ea')

Every joint bends (neck, waist, shoulders, elbows, hips, knees) and the face is drawn with real shapes, so it stays sharp up close.
"""
import math

from kit import arc, ball, box, empty, flat, mat, oval, tube

CAST = {}
THIGH, SHIN, FOOT, HIP = 0.32, 0.30, 0.10, 0.72      # leg lengths; HIP = how high the hips are when standing
HEAD_W, HEAD_D, HEAD_H = 0.66, 0.56, 0.58


def character(name, **spec):
    """Adds a character (or changes one that ships with the style). See the keys in build()."""
    CAST[name] = {**CAST.get(name, {}), **spec}
    return name


# the town's people. The hero first
character('nico', skin='#d3946a', hair=('curls', '#3a2219'), top=('hoodie', '#ffa21f', '#fff1cf'), legs='#2d62b3', shoes='#f3efe6', brows='#3a2219')
character('lola', skin='#f2c39b', hair=('bob', '#7b3fb5'), top=('overall', '#fdf3df', '#e8476a'), legs='#e8476a', shoes='#4a2d6b', lashes=True, brows='#5b2c88')
character('beto', skin='#efb88e', hair=('sides', '#b9b4ae'), top=('suit', '#2c5f58', '#f6efe0'), legs='#23433f', shoes='#2a211d', extra=['tophat', 'mustache', 'sash'], brows='#a9a29b', wide=1.16)
character('rosa', skin='#a9683f', hair=('bun', '#4c3a35'), top=('apron', '#58b7c9', '#fffaf0'), legs='#37606e', shoes='#c6533d', extra=['kerchief'], lashes=True, brows='#3b2b27', wide=1.08)
character('teo', skin='#f6cfaa', hair=('spikes', '#d9622b'), top=('stripes', '#3fa35b', '#eaf6d8'), legs='#5b4a3a', shoes='#2f3640', extra=['glasses'], brows='#b64c1d', height=0.9)
character('maya', skin='#7c4a2f', hair=('puffs', '#20161a'), top=('dress', '#ffd23e', '#ff7a59'), legs='#7c4a2f', shoes='#ff7a59', lashes=True, brows='#20161a', height=0.86)
character('gus', skin='#e8ad84', hair=('flat', '#5c4033'), top=('vest', '#c8dbe8', '#b8433a'), legs='#4d5966', shoes='#6b4226', extra=['beard', 'beanie'], brows='#5c4033', wide=1.2, height=1.06)
character('ines', skin='#f0bd93', hair=('long', '#e3b04b'), top=('jacket', '#f7f2ea', '#3d6fd1'), legs='#2c3350', shoes='#d94f4f', lashes=True, brows='#b88a30')

FACES = {
    # eye: how open; pupil: its size; brow: (height, tilt; + = angry, - = worried); mouth: one of MOUTHS
    'calm':     dict(eye=1.0, pupil=1.0, brow=(0.0, 0), mouth='smile'),
    'happy':    dict(eye=1.0, pupil=1.12, brow=(0.03, -4), mouth='grin'),
    'laugh':    dict(eye=0.22, pupil=1.0, brow=(0.05, -6), mouth='grin'),
    'sly':      dict(eye=0.55, pupil=1.0, brow=(-0.01, 10), mouth='smirk'),
    'surprise': dict(eye=1.22, pupil=0.72, brow=(0.085, -6), mouth='o'),
    'scared':   dict(eye=1.25, pupil=0.5, brow=(0.07, -20), mouth='scream'),
    'worried':  dict(eye=1.05, pupil=0.85, brow=(0.04, -20), mouth='tense'),
    'sad':      dict(eye=0.8, pupil=1.05, brow=(0.02, -22), mouth='frown'),
    'angry':    dict(eye=0.78, pupil=0.85, brow=(-0.035, 22), mouth='teeth'),
    'bored':    dict(eye=0.45, pupil=1.0, brow=(-0.015, 0), mouth='line'),
    'sleepy':   dict(eye=0.08, pupil=1.0, brow=(0.0, -4), mouth='line'),
}


class Body:
    """The objects of one character. Actor (actor.py) moves the joints in J and calls face()."""

    def __init__(self, name, spec, uid):
        self.name, self.spec = name, spec
        s = spec
        W = s.get('wide', 1.0)
        self.root = empty('A_%s' % uid)
        self.size = s.get('height', 1.0)
        J = self.J = {}
        skin, top = s['skin'], s['top']
        kind, c1, c2 = (*top, '#ffffff')[:3]
        legs, shoes = s['legs'], s['shoes']
        J['body'] = empty('body', self.root)                       # bounces, leans and squashes
        J['hips'] = empty('hips', J['body'], (0, 0, HIP))
        bare = kind == 'dress'
        for side, k in ((1, 'l'), (-1, 'r')):                      # facing -Y, the character's left hand is at +X
            hip = J['hip_' + k] = empty('hip', J['hips'], (side * 0.14 * W, 0, 0))
            box((0.235, 0.26, THIGH + 0.12), legs, hip, (0, 0, -THIGH / 2), r=0.07)
            knee = J['knee_' + k] = empty('knee', hip, (0, 0, -THIGH))
            box((0.215, 0.24, SHIN + 0.1), legs, knee, (0, 0, -SHIN / 2 + 0.01), r=0.07)
            if bare:
                box((0.225, 0.25, 0.1), '#fff7ea', knee, (0, 0, -SHIN + 0.03), r=0.03)
            foot = J['foot_' + k] = empty('foot', knee, (0, 0, -SHIN))
            box((0.25, 0.37, 0.15), shoes, foot, (0, -0.055, -FOOT + 0.085), r=0.055)
            box((0.265, 0.39, 0.045), '#fdfbf5' if shoes.lower() not in ('#f3efe6', '#fdfbf5') else '#d8574a', foot, (0, -0.055, -FOOT + 0.022), r=0.02)
        box((0.5 * W, 0.31, 0.2), legs, J['hips'], (0, 0, 0.03), r=0.07)
        t = J['waist'] = empty('waist', J['hips'], (0, 0, 0.06))
        self._clothes(t, kind, c1, c2, W, skin)
        sleeve, cuff = {'overall': (c1, c1), 'apron': (c1, c1), 'vest': (c1, c1), 'jacket': (c2, c2)}.get(kind, (c1, c1))
        short = kind in ('overall', 'dress')
        for side, k in ((1, 'l'), (-1, 'r')):
            sh = J['sh_' + k] = empty('shoulder', t, (side * (0.28 * W + 0.095), 0, 0.46))
            box((0.2, 0.23, 0.36), sleeve, sh, (0, 0, -0.115), r=0.075)
            el = J['el_' + k] = empty('elbow', sh, (0, 0, -0.255))
            box((0.17 if short else 0.185, 0.19 if short else 0.205, 0.31), skin if short else sleeve, el, (0, 0, -0.1), r=0.065)
            if not short:
                box((0.2, 0.22, 0.06), c2 if kind in ('hoodie', 'stripes') else cuff, el, (0, 0, -0.225), r=0.025)
            hand = J['hand_' + k] = empty('hand', el, (0, 0, -0.31))
            box((0.17, 0.18, 0.16), skin, hand, (0, 0, 0.0), r=0.06)
            box((0.06, 0.07, 0.11), skin, hand, (-side * 0.03, -0.1, 0.025), (20, 0, 0), r=0.028)      # thumb
        tube(0.1, 0.12, skin, t, (0, 0, 0.6))
        h = J['head'] = empty('head', t, (0, 0, 0.6))
        box((HEAD_W, HEAD_D, HEAD_H), skin, h, (0, 0, HEAD_H / 2 + 0.02), r=0.13)
        for side in (1, -1):
            box((0.07, 0.13, 0.15), skin, h, (side * (HEAD_W / 2 + 0.015), 0.02, 0.27), r=0.03)
        self._hair(h, *s['hair'])
        self._face(h, s)
        for e in s.get('extra', []):
            if e in EXTRAS:
                EXTRAS[e](self, h, t, W)
            else:
                raise ValueError('unknown extra %r for %s (there are: %s)' % (e, name, ', '.join(EXTRAS)))

    # ------------------------------------------------------------------ clothes
    def _clothes(self, t, kind, a, b, W, skin):
        w, d, h = 0.56 * W, 0.34, 0.58
        f = -d / 2                                                 # the front of the chest
        z = h / 2
        torso = lambda c, **k: box((w, d, h), c, t, (0, 0, z), r=0.09, **k)
        if kind == 'hoodie':
            torso(a)
            box((w + 0.02, d + 0.02, 0.09), b, t, (0, 0, 0.04), r=0.035)
            box((w * 0.62, 0.05, 0.17), a, t, (0, f - 0.012, 0.17), r=0.024)                        # pocket
            box((w * 0.8, d * 0.95, 0.13), a, t, (0, 0.05, h + 0.0), r=0.06)                        # hood
            for x in (-0.07, 0.07):
                box((0.026, 0.026, 0.16), b, t, (x, f - 0.012, h - 0.12), r=0.012)
            flat(oval(0.15, 0.15), b, t, (0, f - 0.004, 0.35))
            flat(oval(0.09, 0.09), a, t, (0, f - 0.007, 0.35))
        elif kind == 'stripes':
            torso(a)
            for i in range(3):
                box((w + 0.012, d + 0.012, 0.07), b, t, (0, 0, 0.1 + i * 0.155), r=0.03)
            box((0.3, 0.27, 0.07), b, t, (0, 0, h), r=0.03)
        elif kind == 'overall':
            torso(a)
            box((w + 0.025, d + 0.025, 0.25), b, t, (0, 0, 0.11), r=0.07)
            box((w * 0.64, 0.05, 0.22), b, t, (0, f - 0.008, 0.33), r=0.022)
            for x in (-1, 1):
                box((0.07, d + 0.04, 0.05), b, t, (x * w * 0.27, 0, h - 0.005), r=0.02)
                box((0.07, 0.035, 0.17), b, t, (x * w * 0.27, f - 0.01, h - 0.1), r=0.015)
                tube(0.03, 0.02, '#ffd257', t, (x * w * 0.25, f - 0.036, 0.4), (90, 0, 0))
            box((0.15, 0.02, 0.11), a, t, (0, f - 0.032, 0.31), r=0.009)
        elif kind == 'suit':
            torso(a)
            box((0.19, 0.03, 0.4), b, t, (0, f - 0.003, 0.37), r=0.012)
            for x in (-1, 1):
                box((0.1, 0.035, 0.36), a, t, (x * 0.1, f - 0.014, 0.4), (0, x * 14, 0), r=0.015)
                box((0.11, 0.05, 0.06), '#c43b3b', t, (x * 0.055, f - 0.03, h - 0.055), (0, x * 14, 0), r=0.022)   # bow tie
            for i in range(2):
                tube(0.022, 0.02, '#ffd257', t, (0, f - 0.018, 0.2 + i * -0.1), (90, 0, 0))
        elif kind == 'apron':
            torso(a)
            box((w * 0.74, 0.04, 0.43), b, t, (0, f - 0.008, 0.24), r=0.018)
            box((w * 0.82, 0.05, 0.3), b, t, (0, f - 0.02, -0.12), r=0.022)
            box((w + 0.02, d + 0.02, 0.05), b, t, (0, 0, 0.1), r=0.02)
            box((0.22, 0.02, 0.11), a, t, (0, f - 0.036, 0.02), r=0.009)
            for x in (-1, 1):
                box((0.05, d + 0.03, 0.04), b, t, (x * w * 0.3, 0, h - 0.005), r=0.015)
        elif kind == 'dress':
            torso(a)
            box((w + 0.14, d + 0.16, 0.34), a, t, (0, 0, -0.06), r=0.08, taper=1.18)
            box((w + 0.03, d + 0.03, 0.06), b, t, (0, 0, 0.13), r=0.025)
            for x, zz in ((-0.14, 0.4), (0.12, 0.45), (0.02, 0.28), (-0.17, 0.24), (0.18, 0.28)):
                flat(oval(0.06, 0.06), b, t, (x, f - 0.004, zz))
        elif kind == 'vest':
            torso(a)
            for x in (-1, 1):
                box((w * 0.4, d + 0.05, h * 0.94), b, t, (x * w * 0.32, 0, z - 0.01), r=0.06)
                box((0.13, 0.03, 0.09), b, t, (x * w * 0.32, f - 0.035, 0.2), r=0.012)
            box((w * 0.9, 0.06, h * 0.9), b, t, (0, d / 2, z), r=0.025)
        elif kind == 'jacket':
            torso(a)
            for x in (-1, 1):
                box((w * 0.36, d + 0.05, h + 0.02), b, t, (x * w * 0.35, 0, z), r=0.06)
                box((0.08, 0.05, 0.2), b, t, (x * 0.1, f - 0.02, h - 0.1), (0, x * 18, 0), r=0.02)
            box((w, 0.06, h), b, t, (0, d / 2 - 0.005, z), r=0.025)
        else:
            torso(a)                                                # 'tee': plain, with a stripe across the chest
            box((w + 0.012, d + 0.012, 0.1), b, t, (0, 0, 0.36), r=0.035)

    # ------------------------------------------------------------------ hair (the head goes from z 0.02 to 0.60)
    def _hair(self, h, kind, c):
        w, d, top = HEAD_W, HEAD_D, 0.02 + HEAD_H
        cap = lambda z=0.17, o=0.05: box((w + o, d + o, z), c, h, (0, 0.012, top - z / 2 + 0.035), r=0.1)
        back = lambda z, o=0.05: box((w + o, 0.2, z), c, h, (0, d / 2 - 0.07, top - z / 2 + 0.02), r=0.08)
        if kind == 'curls':
            cap(0.14)
            back(0.36)
            for i in range(5):
                for j in range(4):
                    x, y = (i - 2) * 0.152, (j - 1.5) * 0.16
                    k = 1 - 0.35 * (abs(i - 2) / 2) ** 2
                    box((0.19, 0.19, 0.19), c, h, (x, y - 0.01, top + 0.065 * k), ((i * 37 + j * 23) % 40 - 20, (i * 53 + j * 31) % 40 - 20, (i * 29 + j * 47) % 60), r=0.07)
        elif kind == 'spikes':
            cap(0.15)
            back(0.3)
            for i in range(5):
                for j in range(3):
                    box((0.14, 0.15, 0.25), c, h, ((i - 2) * 0.145, (j - 1) * 0.18, top + 0.06), (-14 + j * -16, (i - 2) * 13, 0), r=0.045, taper=1.25)
        elif kind == 'bob':
            cap(0.2, 0.08)
            back(0.6, 0.08)
            for x in (-1, 1):
                box((0.13, 0.42, 0.5), c, h, (x * (w / 2 + 0.005), 0.07, 0.33), r=0.055)
            box((w * 0.94, 0.11, 0.15), c, h, (0, -d / 2 + 0.005, top - 0.055), r=0.05)              # fringe
            box((0.12, 0.05, 0.06), '#ffd257', h, (w / 2 - 0.08, -d / 2 - 0.055, top - 0.03), (0, 20, 0), r=0.02)   # clip
        elif kind == 'long':
            cap(0.18, 0.08)
            back(0.95, 0.06)
            for x in (-1, 1):
                box((0.12, 0.3, 0.72), c, h, (x * (w / 2 + 0.005), 0.1, 0.24), r=0.05)
            box((w * 0.56, 0.1, 0.14), c, h, (-0.13, -d / 2 + 0.01, top - 0.04), (0, -10, 0), r=0.045)
            box((w * 0.42, 0.1, 0.12), c, h, (0.18, -d / 2 + 0.01, top - 0.03), (0, 14, 0), r=0.045)
        elif kind == 'bun':
            cap(0.16)
            back(0.42)
            box((0.3, 0.3, 0.26), c, h, (0, 0.06, top + 0.14), r=0.1)
        elif kind == 'puffs':
            cap(0.15)
            back(0.36)
            for x in (-1, 1):
                box((0.3, 0.3, 0.3), c, h, (x * 0.31, 0.05, top + 0.07), (0, x * 25, 0), r=0.12)
                box((0.12, 0.13, 0.07), '#ff7a59', h, (x * 0.22, 0.04, top + 0.0), (0, x * 40, 0), r=0.03)
        elif kind == 'flat':
            cap(0.2)
            back(0.34)
        elif kind == 'sides':
            for x in (-1, 1):
                box((0.1, 0.34, 0.26), c, h, (x * (w / 2 + 0.002), 0.08, 0.36), r=0.045)
            box((w + 0.02, 0.12, 0.26), c, h, (0, d / 2 - 0.03, 0.34), r=0.05)
        elif kind != 'none':
            raise ValueError('unknown hair %r' % kind)

    # ------------------------------------------------------------------ face
    def _face(self, h, s):
        y = -HEAD_D / 2
        F = self.F = empty('face', h, (0, y, 0))
        white, dark = mat('#ffffff', 0.35), mat('#17131c', 0.3)
        self.eyes, self.brows = [], []
        for x in (0.145, -0.145):
            e = empty('eye', F, (x, -0.003, 0.315))
            flat(oval(0.178, 0.222), mat('#2a1d1a', 0.5), e, (0, 0.0015, 0.004), name='rim')
            flat(oval(0.158, 0.2), white, e, (0, -0.001, 0))
            p = empty('pupil', e, (0, -0.0025, 0))
            flat(oval(0.098, 0.124), dark, p)
            flat(oval(0.036, 0.042), mat('#ffffff', glow=1.0), p, (-0.02, -0.0015, 0.028))
            if s.get('lashes'):
                for a in (-1, 0, 1):
                    flat([(-0.011, 0), (0.011, 0), (0.0, 0.05)], dark, e, (math.copysign(0.052, x) + a * 0.022, 0.0005, 0.086 - abs(a) * 0.008), (0, math.copysign(26, x) + a * 18, 0))
            self.eyes.append((e, p))
            b = box((0.165, 0.035, 0.042), s.get('brows', '#2a1d1a'), F, (x, -0.012, 0.465), r=0.016)
            self.brows.append((b, 1 if x > 0 else -1))
        for x in (0.235, -0.235):
            flat(oval(0.085, 0.05), mat(s.get('cheeks', '#f08a7c'), 0.8), F, (x, -0.002, 0.178))
        m = self.mouths = {}
        at = (0, -0.003, 0.13)
        red, tongue, tooth = mat('#5a1420', 0.5), mat('#e8626c', 0.5), mat('#fffdf6', 0.4)

        def mouth(name, *parts):
            e = empty('mouth_' + name, F, at)
            for i, (pts, c, dx, dz) in enumerate(parts):
                flat(pts, c, e, (dx, -0.0016 * i, dz))
            m[name] = e
        half = oval(0.25, 0.23, a0=180, a1=360)
        mouth('smile', (arc(0.21, 0.065, 0.027), dark, 0, 0))
        mouth('smirk', (arc(0.17, 0.045, 0.027), dark, 0.035, 0.005))
        mouth('frown', (arc(0.19, -0.06, 0.027), dark, 0, 0))
        mouth('line', (arc(0.16, 0.004, 0.026), dark, 0, 0))
        mouth('tense', (arc(0.12, -0.028, 0.024), dark, 0.012, 0))
        mouth('grin', (half, red, 0, 0.05), (oval(0.14, 0.08, a0=180, a1=360), tongue, 0, -0.015), ([(-0.115, 0), (0.115, 0), (0.105, -0.036), (-0.105, -0.036)], tooth, 0, 0.05))
        mouth('o', (oval(0.11, 0.13), red, 0, -0.005), (oval(0.065, 0.045), tongue, 0, -0.04))
        mouth('scream', (oval(0.2, 0.19), red, 0, -0.01), (oval(0.12, 0.06), tongue, 0, -0.065), ([(-0.07, 0), (0.07, 0), (0.06, -0.03), (-0.06, -0.03)], tooth, 0, 0.07))
        mouth('teeth', ([(-0.11, 0.04), (0.11, 0.04), (0.11, -0.04), (-0.11, -0.04)], dark, 0, 0), ([(-0.098, 0.028), (0.098, 0.028), (0.098, -0.028), (-0.098, -0.028)], tooth, 0, 0), ([(-0.1, 0.004), (0.1, 0.004), (0.1, -0.004), (-0.1, -0.004)], dark, 0, 0))
        mouth('talk', (oval(0.17, 0.14), red, 0, 0), (oval(0.1, 0.05), tongue, 0, -0.035), ([(-0.06, 0), (0.06, 0), (0.05, -0.024), (-0.05, -0.024)], tooth, 0, 0.058))

    def face(self, eye, pupil, brow, mouth, look=(0, 0), blink=0.0, open_=None):
        """Sets the face: numbers come already blended from Actor. open_: how open the talking mouth is (None = not talking)."""
        e = max(0.06, eye * (1 - blink))
        for o, p in self.eyes:
            o.scale = (1 + 0.06 * max(0, eye - 1), 1, e)
            p.location.x, p.location.z = look[0] * 0.03, look[1] * 0.034
            p.scale = (pupil, 1, pupil * min(1.0, 0.5 + 0.5 * e) / max(e, 0.35) if e < 1 else pupil / e)
        for b, side in self.brows:
            b.location.z = 0.465 + brow[0] + 0.02 * min(0, e - 1)
            b.rotation_euler.y = math.radians(-brow[1] * side)
        show = 'talk' if open_ is not None and open_ > 0.12 else mouth
        for k, o in self.mouths.items():
            o.scale = (0, 0, 0) if k != show else (1, 1, 1) if show != 'talk' else (0.75 + 0.3 * open_, 1, 0.35 + 0.85 * open_)


# ---------------------------------------------------------------------- extras: anything worn. Add yours with @extra('name')
EXTRAS = {}


def extra(name):
    def add(fn):
        EXTRAS[name] = fn
        return fn
    return add


@extra('glasses')
def _glasses(b, head, torso, W):
    y = -HEAD_D / 2 - 0.03
    for x in (-1, 1):
        for dx, dz, sx, sz in ((0, 0.125, 0.25, 0.026), (0, -0.125, 0.25, 0.026), (0.117, 0, 0.026, 0.25), (-0.117, 0, 0.026, 0.25)):
            box((sx, 0.03, sz), '#23283a', head, (x * 0.15 + dx, y, 0.315 + dz), r=0.01)
        box((0.025, 0.3, 0.03), '#23283a', head, (x * 0.335, -0.14, 0.34), r=0.01)


@extra('mustache')
def _mustache(b, head, torso, W):
    c = b.spec['hair'][1]
    for x in (-1, 1):
        box((0.17, 0.07, 0.075), c, head, (x * 0.08, -HEAD_D / 2 - 0.02, 0.205), (0, x * 16, 0), r=0.03)


@extra('beard')
def _beard(b, head, torso, W):
    c = b.spec['hair'][1]
    for x in (-1, 1):
        box((0.1, 0.4, 0.27), c, head, (x * 0.31, -0.08, 0.13), r=0.045)
    box((0.6, 0.12, 0.13), c, head, (0, -HEAD_D / 2 + 0.02, 0.0), r=0.05)
    box((0.24, 0.06, 0.04), c, head, (0, -HEAD_D / 2 - 0.012, 0.212), r=0.018)


@extra('tophat')
def _tophat(b, head, torso, W):
    z = 0.02 + HEAD_H
    tube(0.43, 0.05, '#23433f', head, (0, 0, z + 0.01), sides=8)
    tube(0.27, 0.34, '#23433f', head, (0, 0, z + 0.19), top=0.3, sides=8)
    tube(0.285, 0.075, '#ffd257', head, (0, 0, z + 0.07), sides=8)


@extra('beanie')
def _beanie(b, head, torso, W):
    z = 0.02 + HEAD_H
    box((0.74, 0.64, 0.23), '#2f7d8c', head, (0, 0.01, z + 0.02), r=0.1)
    box((0.77, 0.67, 0.1), '#f2b632', head, (0, 0.01, z - 0.06), r=0.045)


@extra('cap')
def _cap(b, head, torso, W):
    z = 0.02 + HEAD_H
    c = b.spec.get('cap', '#e0443e')
    box((0.72, 0.62, 0.2), c, head, (0, 0.01, z + 0.02), r=0.09)
    box((0.5, 0.3, 0.05), c, head, (0, -0.4, z - 0.04), (-8, 0, 0), r=0.022)


@extra('kerchief')
def _kerchief(b, head, torso, W):
    z = 0.02 + HEAD_H
    box((0.73, 0.5, 0.1), '#e2574c', head, (0, -0.03, z + 0.01), (6, 0, 0), r=0.045)
    for x in (-0.2, 0, 0.2):
        tube(0.028, 0.02, '#fff5e0', head, (x, -0.283, z + 0.035), (90, 0, 0))


@extra('sash')
def _sash(b, head, torso, W):
    box((0.12, 0.03, 0.72), '#e8b12c', torso, (0, -0.2, 0.28), (0, 43, 0), r=0.012)
    tube(0.07, 0.03, '#d8453c', torso, (0.2 * W, -0.225, 0.1), (90, 0, 0), sides=10)


@extra('backpack')
def _backpack(b, head, torso, W):
    box((0.42, 0.2, 0.44), b.spec.get('backpack', '#d9483b'), torso, (0, 0.26, 0.3), r=0.07)
    box((0.3, 0.08, 0.18), '#ffd257', torso, (0, 0.37, 0.22), r=0.03)
