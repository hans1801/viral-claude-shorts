"""How a character moves. Every pose is computed from the time t, so any frame can be drawn on its own.

Times are seconds from the start of the scene. Places are (x, y) on the floor. Angles are degrees: yaw 0 looks at the camera,
90 looks to the right of the frame, -90 to the left, 180 away.
"""
import math

from cast import CAST, FACES, FOOT, HIP, SHIN, THIGH, Body
from kit import clamp, empty, mix, pop, rng, smooth

ZERO = dict(z=0.0, lean=0.0, roll=0.0, spin=0.0, sq=1.0, hip_l=0.0, hip_r=0.0, out_l=2.0, out_r=2.0, knee_l=0.0, knee_r=0.0,
            sh_l=0.0, sh_r=0.0, wing_l=7.0, wing_r=7.0, tw_l=0.0, tw_r=0.0, el_l=12.0, el_r=12.0, wst=0.0, wyaw=0.0, wroll=0.0,
            nod=0.0, hyaw=0.0, hroll=0.0, lift=0.0)


def angle_to(a, b):
    """The yaw that looks from a to b."""
    return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))


class Actor:
    def __init__(self, world, who, at=(0, 0), yaw=0, face='calm', uid=None):
        if who not in CAST:
            raise ValueError('there is no character %r (there are: %s). Add it with character(%r, ...)' % (who, ', '.join(CAST), who))
        self.w, self.who, self.id = world, who, uid or who
        self.b = Body(who, CAST[who], self.id)
        self.size = self.b.size
        self.r = rng(world.scene['id'], self.id)
        self.phase = self.r.random() * 6
        self.floor, at = (at[2] if len(at) > 2 else 0.0), tuple(at[:2])   # at=(x, y, height) to stand on something
        self.path = [(0.0, 0.0, at, at, None, 1)]        # (t0, t1, from, to, gait, forwards or backwards)
        self.turns = [(-9.0, 0.01, float(yaw))]                        # (t, how long, yaw)
        self.faces = [(-9.0, face)]
        self.looks = [(-9.0, 0.0, 0.0)]
        self.acts = []                                                # (name, t0, t1, options)
        self.talks, self.holds, self.blinks, self.stares = [], [], [], []

    # ------------------------------------------------------------------ orders
    def _go(self, gait, to, t, dur, speed, yaw, back=False):
        a = self.path[-1]
        start = a[3]
        if t < a[1] - 1e-6:
            raise ValueError('%s: goes somewhere at %.2f s but is still walking until %.2f s' % (self.id, t, a[1]))
        d = math.dist(start, to)
        dur = dur or max(0.25, d / speed)
        self.path.append((t, t + dur, start, tuple(to), gait, -1 if back else 1))
        if d > 0.05:
            # from the first frame it already looks where it goes; later it turns first
            self.turns.append((t - (9 if t <= 0 else 0.05), 0.18, angle_to(to, start) if back else angle_to(start, to)))
            if yaw is not None:
                self.turns.append((t + dur - 0.08, 0.22, float(yaw)))
        return t + dur

    def walk(self, to, t=0.0, dur=None, yaw=None, back=False):
        """Walks to a place. yaw: where it looks when it arrives. back: walks backwards. Returns the time it arrives."""
        return self._go('walk', to, t, dur, 1.7 * self.size, yaw, back)

    def run(self, to, t=0.0, dur=None, yaw=None, panic=False):
        """Runs. panic: with the arms up in the air."""
        return self._go('panic' if panic else 'run', to, t, dur, 4.4 * self.size, yaw)

    def turn(self, yaw, t=0.0, dur=0.25):
        self.turns.append((t, dur, float(yaw)))
        return self

    def turn_to(self, other, t=0.0, dur=0.25):
        """Turns towards another actor or a place."""
        p = other.pos(t) if isinstance(other, Actor) else other
        return self.turn(angle_to(self.pos(t), p), t, dur)

    def face(self, name, t=0.0):
        if name not in FACES:
            raise ValueError('there is no face %r (there are: %s)' % (name, ', '.join(FACES)))
        self.faces.append((t, name))
        self.faces.sort(key=lambda f: f[0])
        return self

    def look(self, side=0.0, up=0.0, t=0.0):
        """Looks with the eyes and the head: side -1 (left of the frame) .. 1 (right), up -1 .. 1."""
        self.looks.append((t, side, up))
        self.looks.sort(key=lambda f: f[0])
        return self

    def blink(self, t, dur=0.24):
        """Closes its eyes for a moment (everybody blinks on their own: this is for a blink that matters)."""
        self.blinks.append((t, t + dur))
        return self

    def stare(self, t0=0.0, t1=99.0):
        """Doesn't blink."""
        self.stares.append((t0, t1))
        return self

    def talk(self, t0, t1):
        self.talks.append((t0, t1))
        return self

    def _act(self, name, t, dur, **o):
        self.acts.append((name, t, t + dur, o))
        self.acts.sort(key=lambda a: a[1])
        return self

    def jump(self, t, high=0.75, times=1):
        """Squats, flies and lands. t is the moment its feet leave the floor."""
        air = 2 * math.sqrt(2 * high / 14.0)
        for i in range(times):
            self._act('jump', t + i * (air + 0.22) - 0.2, air + 0.5, high=high, air=air)
        return self

    def fall(self, t, side=1, stay=9.0):
        """Falls sideways (side 1 = to the right of the frame, -1 = left), or on its back with side=0. stay: seconds on the floor."""
        return self._act('fall', t, stay + 0.5, side=side)

    def wave(self, t, dur=1.4, hand='r'):
        return self._act('wave', t, dur, hand=hand)

    def point(self, t, dur=1.2, yaw=0.0, up=0.0, hand=None):
        """Points with a straight arm. yaw: to the side, compared with where the body looks. up: degrees above the horizon."""
        return self._act('point', t, dur, hand=hand or ('l' if yaw > 0 else 'r'), yaw=yaw, up=up)

    def scare(self, t, dur=1.2):
        """Jumps back in fright and shakes."""
        return self._act('scare', t, dur)

    def cheer(self, t, dur=1.5):
        return self._act('cheer', t, dur)

    def shrug(self, t, dur=1.1):
        return self._act('shrug', t, dur)

    def think(self, t, dur=1.5):
        return self._act('think', t, dur)

    def facepalm(self, t, dur=1.3):
        return self._act('facepalm', t, dur)

    def sit(self, t=0.0, dur=99.0, high=0.5):
        """Sits on something this high."""
        return self._act('sit', t, dur, high=high / self.size)

    def pose(self, t, dur, **joints):
        """Your own pose: any of the joints in ZERO, in degrees."""
        bad = set(joints) - set(ZERO)
        if bad:
            raise ValueError('unknown joints %s (there are: %s)' % (sorted(bad), ', '.join(ZERO)))
        return self._act('pose', t, dur, joints=joints)

    def hold(self, thing, t=0.0, dur=99.0, hands='both', scale=1.0):
        """Holds a prop (its name, or one made with w.prop) in both hands, or in 'l' or 'r'."""
        o = self.w.prop(thing) if isinstance(thing, str) else thing
        grip = empty('grip', self.b.J['waist'] if hands == 'both' else self.b.J['hand_' + hands])
        grip.location = (0, -0.47, 0.22) if hands == 'both' else (0, -0.07, -0.05)
        if hands != 'both':
            grip.rotation_euler.x = math.radians(80)
        o.parent, o.location = grip, (0, 0, 0)
        self.holds.append((t, t + dur, hands, grip, scale))
        return o

    # ------------------------------------------------------------------ where it is
    def leg(self, t):
        k = self.path[0]
        for p in self.path:
            if p[0] <= t:
                k = p
        return k

    def pos(self, t):
        t0, t1, a, b, gait, way = self.leg(t)
        if t1 <= t0:
            return a
        u = clamp((t - t0) / (t1 - t0))
        e = min(0.3, 0.16 / max(0.16, t1 - t0))                     # starts and stops softly, steady in the middle
        s = lambda x: x * x / (2 * e) if x < e else x - e / 2 if x < 1 - e else 1 - e - (1 - x) ** 2 / (2 * e)
        v = s(u) / (1 - e)
        return (mix(a[0], b[0], v), mix(a[1], b[1], v))

    def yaw(self, t):
        y = self.turns[0][2]
        for t0, d, to in sorted(self.turns, key=lambda k: k[0])[1:]:
            if t <= t0:
                break
            y += ((to - y + 180) % 360 - 180) * smooth((t - t0) / max(d, 1e-3))
        return y

    # ------------------------------------------------------------------ the pose
    def _base(self, t):
        p = dict(ZERO)
        b = math.sin(t * 2.6 + self.phase)
        p.update(wst=0.8 * b, sh_l=2 * b, sh_r=-2 * b, sq=1 + 0.006 * b, nod=1.2 * math.sin(t * 1.7 + self.phase), hroll=1.5 * math.sin(t * 1.1 + self.phase))
        t0, t1, a, c, gait, way = self.leg(t)
        if gait and t0 <= t <= t1 + 0.12:
            on = smooth((t - t0) / 0.1) * (1 - smooth((t - t1 + 0.06) / 0.16))
            q = way * math.dist(a, self.pos(t)) / self.size
            g = {}
            if gait == 'walk':
                f = q / 0.92 * 2 * math.pi
                s, k = math.sin(f), math.cos(f)
                g.update(hip_l=30 * s, hip_r=-30 * s, knee_l=8 + 34 * max(0, k), knee_r=8 + 34 * max(0, -k), sh_l=-32 * s, sh_r=32 * s,
                         el_l=24, el_r=24, wyaw=-6 * s, wroll=3 * s, hyaw=4 * s, lean=2 * way, lift=0.02 * abs(s))
            else:
                f = q / 1.75 * 2 * math.pi
                s, k = math.sin(f), math.cos(f)
                g.update(hip_l=12 + 52 * s, hip_r=12 - 52 * s, knee_l=22 + 70 * max(0, k), knee_r=22 + 70 * max(0, -k), sh_l=-58 * s, sh_r=58 * s,
                         el_l=88, el_r=88, wyaw=-11 * s, lean=12, nod=-8, lift=0.13 * abs(k) ** 1.3)
                if gait == 'panic':
                    w = math.sin(f * 2)
                    g.update(sh_l=165 + 14 * w, sh_r=165 - 14 * w, wing_l=22, wing_r=22, el_l=18 + 14 * w, el_r=18 - 14 * w, lean=6)
            for j, v in g.items():
                p[j] = mix(p[j], v, on)
        return p

    def _layer(self, name, t, t0, t1, o):
        """One action: its joints, and how strong it is now (0..1; a bit over 1 = it overshoots)."""
        u, left = t - t0, t1 - t
        on = pop(u / 0.24, 1.3) * smooth(left / 0.18) if left > 0 and u > 0 else 0.0
        h = o.get('hand', 'r')
        if name == 'wave':
            return on, {'sh_' + h: 20, 'wing_' + h: 158, 'el_' + h: 14, 'tw_' + h: 0, 'wroll': 3 if h == 'r' else -3, 'hroll': 7 if h == 'r' else -7,
                        'wing_' + h + '+': 17 * math.sin(u * 13)}
        if name == 'point':
            s = 1 if h == 'l' else -1
            return on, {'sh_' + h: 90 + o['up'], 'wing_' + h: 2, 'tw_' + h: o['yaw'], 'el_' + h: 0, 'lean': 4, 'wyaw': -s * 8}
        if name == 'cheer':
            k = math.sin(u * 12)
            return on, {'sh_l': 170, 'sh_r': 170, 'wing_l': 24 + 8 * k, 'wing_r': 24 - 8 * k, 'el_l': 10, 'el_r': 10, 'lift': 0.1 * abs(k), 'nod': -8}
        if name == 'shrug':
            return on, {'sh_l': 28, 'sh_r': 28, 'wing_l': 32, 'wing_r': 32, 'tw_l': 25, 'tw_r': -25, 'el_l': 92, 'el_r': 92, 'hroll': 10, 'wst': -4}
        if name == 'think':
            return on, {'sh_r': 62, 'tw_r': 30, 'wing_r': 0, 'el_r': 118, 'sh_l': 34, 'tw_l': -42, 'el_l': 88, 'nod': -3, 'hroll': -8, 'hyaw': 8}
        if name == 'facepalm':
            return on, {'sh_r': 96, 'tw_r': 22, 'wing_r': 0, 'el_r': 118, 'nod': 20, 'wst': 9}
        if name == 'scare':
            hop = max(0.0, math.sin(clamp(u / 0.34) * math.pi))
            k = math.sin(u * 46) * clamp(u / 0.3)
            return on, {'sh_l': 74, 'sh_r': 74, 'wing_l': 16, 'wing_r': 16, 'el_l': 96 + 3 * k, 'el_r': 96 - 3 * k, 'wst': -13, 'nod': 8, 'knee_l': 24, 'knee_r': 24,
                        'hip_l': 15, 'hip_r': 15, 'lift': 0.14 * hop, 'wroll': 1.6 * k}
        if name == 'pose':
            return on, o['joints']
        if name == 'sit':
            drop = HIP - o['high']
            return smooth(u / 0.3) * smooth(left / 0.3), {'hip_l': 88, 'hip_r': 88, 'knee_l': 86, 'knee_r': 86, 'z': -drop, 'sh_l': 28, 'sh_r': 28, 'el_l': 46, 'el_r': 46}
        return 0.0, {}

    def _jump(self, p, t, t0, o):
        """The jump works on the whole body: squat, stretch, fly, land, recover."""
        u, hi, air = t - t0, o['high'], o['air']
        squat = dict(hip_l=46, hip_r=46, knee_l=86, knee_r=86, sh_l=-48, sh_r=-48, lean=10, el_l=10, el_r=10)
        fly = dict(hip_l=24, hip_r=-8, knee_l=58, knee_r=34, sh_l=150, sh_r=150, wing_l=28, wing_r=28, el_l=14, el_r=14, nod=-6, lean=0)
        if u < 0.2:
            k = smooth(u / 0.12) * (1 - smooth((u - 0.14) / 0.06) * 0.8)
            q, s = squat, 1 - 0.1 * k
        elif u < 0.2 + air:
            v = (u - 0.2) / air
            k, q = smooth(v / 0.22), fly
            p['lift'] = 4 * hi * v * (1 - v)
            s = 1 + 0.13 * max(0, 1 - v * 4)
        else:
            v = (u - 0.2 - air) / 0.3
            k, q = math.exp(-5 * v) * (1 - v), squat
            s = 1 - 0.16 * math.exp(-5 * v) * math.cos(v * 9) * (1 - clamp(v))
        for j, x in q.items():
            p[j] = mix(p[j], x, clamp(k))
        p['sq'] *= s

    def _fall(self, p, t, t0, t1, o):
        u, side = t - t0, o['side']
        up = smooth((t - t1 + 0.4) / 0.4)
        v = clamp(u / 0.42)
        k = v * v
        if u > 0.42:                                                # two little bounces on the floor
            q = u - 0.42
            k = 1 - 0.09 * abs(math.sin(q * 11)) * math.exp(-q * 6)
        k *= 1 - up
        if side:
            p['roll'] = 90 * k * side
            p['z'] += 0.36 * k
            low, high = ('l', 'r') if side > 0 else ('r', 'l')
            flail = math.sin(u * 22) * 18 * (1 - clamp(u / 0.8))
            for j, x in {'wing_' + low: 165, 'sh_' + low: 10, 'wing_' + high: 24, 'sh_' + high: 30 + flail, 'hip_' + high: 26, 'knee_' + high: 48, 'hip_' + low: 4,
                         'knee_' + low: 12, 'hroll': -10 * side}.items():
                p[j] = mix(p[j], x, smooth(k))
        else:
            p['lean'] = -90 * k
            p['z'] += 0.2 * k
            for j, x in dict(wing_l=72, wing_r=72, hip_l=14, hip_r=26, knee_l=20, knee_r=44, nod=14).items():
                p[j] = mix(p[j], x, smooth(k))
        p['_down'] = k

    def update(self, t):
        p = self._base(t)
        for t0, t1, hands, grip, scale in self.holds:
            k = smooth((t - t0) / 0.15 + (1 if t0 <= 0 else 0)) * (1 - smooth((t - t1) / 0.12))
            grip.scale = (max(1e-4, k * scale),) * 3
            if hands == 'both':
                for s in 'lr':
                    p['sh_' + s], p['el_' + s], p['wing_' + s] = mix(p['sh_' + s], 34, k), mix(p['el_' + s], 62, k), mix(p['wing_' + s], 1, k)
                    p['tw_' + s] = mix(p['tw_' + s], -14 if s == 'l' else 14, k)
            else:
                p['sh_' + hands], p['el_' + hands] = mix(p['sh_' + hands], 26, k), mix(p['el_' + hands], 76, k)
        for name, t0, t1, o in self.acts:
            if not t0 <= t <= t1:
                continue
            if name == 'jump':
                self._jump(p, t, t0, o)
            elif name == 'fall':
                self._fall(p, t, t0, t1, o)
            else:
                k, q = self._layer(name, t, t0, t1, o)
                for j, x in q.items():
                    if j.endswith('+'):
                        p[j[:-1]] += x * clamp(k)
                    else:
                        p[j] = mix(p[j], x, k)
        self._apply(p, t)
        self._face(p, t)

    def _apply(self, p, t):
        J, R = self.b.J, math.radians
        x, y = self.pos(t)
        r = self.b.root
        r.location = (x, y, self.floor)
        r.rotation_euler = (0, 0, R(self.yaw(t) + p['spin']))
        r.scale = (self.size,) * 3
        # the longest leg touches the floor, however the knees are bent
        reach = max(THIGH * math.cos(R(p['hip_' + s])) + SHIN * math.cos(R(p['hip_' + s] - p['knee_' + s])) + FOOT for s in 'lr')
        down = p.get('_down', 0.0)
        sitting = p['z'] < -0.05 and not down
        g = 0.0 if sitting else (min(reach, HIP) - HIP) * (1 - down)
        b = J['body']
        b.location = (0, 0, p['z'] + p['lift'] + g)
        b.rotation_euler = (R(p['lean']) if down else 0, R(p['roll']), 0)
        s = p['sq']
        b.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)
        J['waist'].rotation_euler = (R(p['wst'] + (0 if down else p['lean'])), R(p['wroll']), R(p['wyaw']))
        for k, side in (('l', 1), ('r', -1)):
            J['hip_' + k].rotation_euler = (R(-p['hip_' + k]), R(-side * p['out_' + k]), 0)
            J['knee_' + k].rotation_euler = (R(p['knee_' + k]), 0, 0)
            flat_ = p['hip_' + k] - p['knee_' + k]
            J['foot_' + k].rotation_euler = (R(clamp(flat_, -40, 35) * (0.2 if p['lift'] > 0.12 else 0.75) * (1 - down)), 0, 0)
            J['sh_' + k].rotation_euler = (R(-p['sh_' + k]), R(-side * p['wing_' + k] * clamp(3 * math.cos(R(p['sh_' + k])), -1, 1)), R(p['tw_' + k]))
            J['el_' + k].rotation_euler = (R(-p['el_' + k]), 0, 0)
        look = self._look(t)
        # yaw is measured from the camera's side: the head turns part of the way and the eyes do the rest
        J['head'].rotation_euler = (R(p['nod'] - 16 * look[1]), R(p['hroll']), R(p['hyaw'] + 30 * look[0]))

    def _look(self, t):
        a = self.looks[0][1:]
        for t0, x, z in self.looks[1:]:
            k = smooth((t - t0) / 0.16)
            a = (mix(a[0], x, k), mix(a[1], z, k))
        return a

    def _face(self, p, t):
        now = [f for f in self.faces if f[0] <= t] or self.faces[:1]
        cur, prev = FACES[now[-1][1]], FACES[now[-2][1]] if len(now) > 1 else FACES[now[-1][1]]
        k = pop((t - now[-1][0]) / 0.16)
        q = t * 0.31 + self.phase
        blink = max(0.0, 1 - abs((q % 1) * 1 / 0.31 - 0.07) / 0.07) if cur['eye'] < 1.15 and not any(a <= t <= b for a, b in self.stares) else 0.0
        for a, b in self.blinks:
            blink = max(blink, smooth((t - a) / 0.08) * (1 - smooth((t - b + 0.08) / 0.08)))
        open_ = None
        if any(a <= t <= b for a, b in self.talks):
            open_ = clamp(0.5 + 0.5 * math.sin(t * 23 + self.phase) * math.cos(t * 9.1))
        self.b.face(mix(prev['eye'], cur['eye'], k), mix(prev['pupil'], cur['pupil'], k),
                    (mix(prev['brow'][0], cur['brow'][0], k), mix(prev['brow'][1], cur['brow'][1], k)), cur['mouth'], self._look(t), blink, open_)
