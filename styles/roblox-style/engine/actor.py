"""How a character moves. Every pose is computed from the time t, so any frame can be drawn on its own.

Times are seconds from the start of the scene. Places are (x, y) on the floor. Angles are degrees: yaw 0 looks at the camera,
90 looks to the right of the frame, -90 to the left, 180 away.
"""
import math

from mathutils import Matrix

from cast import CAST, FACES, HIP, KNEE, U, Body
from kit import clamp, empty, mix, pop, rng, smooth

ZERO = dict(z=0.0, lean=0.0, roll=0.0, spin=0.0, sq=1.0, hip_l=0.0, hip_r=0.0, out_l=0.0, out_r=0.0,
            sh_l=0.0, sh_r=0.0, wing_l=2.0, wing_r=2.0, tw_l=0.0, tw_r=0.0, wst=0.0, wyaw=0.0, wroll=0.0,
            nod=0.0, hyaw=0.0, hroll=0.0, lift=0.0, el_l=8.0, el_r=8.0, ein_l=0.0, ein_r=0.0, kn_l=0.0, kn_r=0.0)
# el: how much the elbow bends (0 straight, 90 the forearm points forward); ein: where the forearm points as it bends,
# 90 = across the chest, -90 = outwards; kn: how much the knee bends (the shin goes back)


def blend(a, b, k):
    """Two poses with the same joints, k of the way from a to b."""
    return {j: mix(a[j], b[j], k) for j in a}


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

    def sneak(self, to, t=0.0, dur=None, yaw=None):
        """Walks on tiptoe, slowly, with the hands up in front: hiding, spying, a surprise."""
        return self._go('sneak', to, t, dur, 0.9 * self.size, yaw)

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

    def nod(self, t, dur=0.9):
        """Says yes with the head."""
        return self._act('nod', t, dur)

    def no(self, t, dur=0.9):
        """Says no with the head."""
        return self._act('no', t, dur)

    def bow(self, t, dur=1.2):
        """Bends forward: thanks, sorry, hello."""
        return self._act('bow', t, dur)

    def look_around(self, t, dur=2.0):
        """Turns the head from one side to the other, looking for something."""
        return self._act('look_around', t, dur)

    def cross(self, t, dur=2.0, away=0.0):
        """Crosses the arms, chin up. away: degrees the head turns away (-40 .. 40), for 'hmph'."""
        return self._act('cross', t, dur, away=away)

    def clap(self, t, dur=1.4):
        return self._act('clap', t, dur)

    def hug(self, t, dur=2.0):
        """Arms open in front, as if hugging. Put the other one 0.9 in front of it, facing it."""
        return self._act('hug', t, dur)

    def push(self, t, dur=0.9):
        """Pushes with both hands. t is the moment the hands hit."""
        return self._act('push', t - 0.25, dur + 0.25)

    def pull(self, t, dur=1.6):
        """Pulls something in front with both hands (a rope, a door, a backpack): leans back and tugs."""
        return self._act('pull', t, dur)

    def grab(self, t, dur=0.9, hand='r'):
        """Bends down and picks something up. To take a prop, hold it from t + dur / 2."""
        return self._act('grab', t, dur, hand=hand)

    def kick(self, t, dur=0.8, leg='r'):
        """Kicks forward. t is the moment the foot hits."""
        return self._act('kick', t - 0.3, dur + 0.3, leg=leg)

    def stomp(self, t, dur=1.2):
        """A tantrum: stamps its feet with the fists down."""
        return self._act('stomp', t, dur)

    def cry(self, t, dur=2.0):
        """Hides the face in its hands and sobs (with face('sad'))."""
        return self._act('cry', t, dur)

    def laugh(self, t, dur=1.6):
        """Laughs with the whole body: leans back, hands on the belly (with face('laugh'))."""
        return self._act('laugh', t, dur)

    def dance(self, t, dur=2.4):
        return self._act('dance', t, dur)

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
        grip.location = (0, -0.6, 0.34) if hands == 'both' else (0, -0.1, -0.06)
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

    def touches(self, other, t):
        """Whether the two bodies are in the same place (they are wide from shoulder to shoulder and thin from front to back)."""
        def spots(a):
            (x, y), r = a.pos(t), math.radians(a.yaw(t))
            return [(x + math.cos(r) * U * k * a.size, y + math.sin(r) * U * k * a.size) for k in (-1.5, -0.5, 0.5, 1.5)]
        return min(math.dist(p, q) for p in spots(self) for q in spots(other)) < 0.4 * U * (self.size + other.size)

    # ------------------------------------------------------------------ the pose
    def _base(self, t):
        p = dict(ZERO)
        b = math.sin(t * 2.6 + self.phase)
        p.update(wst=0.8 * b, sh_l=2 * b, sh_r=-2 * b, el_l=7 + 2 * b, el_r=7 - 2 * b, sq=1 + 0.006 * b, nod=1.2 * math.sin(t * 1.7 + self.phase), hroll=1.5 * math.sin(t * 1.1 + self.phase))
        t0, t1, a, c, gait, way = self.leg(t)
        if gait and t0 <= t <= t1 + 0.12:
            on = smooth((t - t0) / 0.1) * (1 - smooth((t - t1 + 0.06) / 0.16))
            q = way * math.dist(a, self.pos(t)) / self.size
            g = {}
            if gait == 'walk':
                f = q / 1.55 * 2 * math.pi
                s, k = math.sin(f), way * math.cos(f)
                g.update(hip_l=33 * s, hip_r=-33 * s, sh_l=-34 * s, sh_r=34 * s, wyaw=-4 * s, hyaw=3 * s, wroll=1.5 * s, lean=2 * way,
                         kn_l=5 + 34 * max(0.0, k), kn_r=5 + 34 * max(0.0, -k), el_l=14 + 16 * max(0.0, -s), el_r=14 + 16 * max(0.0, s))
            elif gait == 'sneak':
                f = q / 1.0 * 2 * math.pi
                s, k = math.sin(f), math.cos(f)
                g.update(hip_l=24 * s, hip_r=-24 * s, kn_l=34 + 30 * max(0.0, k), kn_r=34 + 30 * max(0.0, -k), sh_l=26 + 6 * s, sh_r=26 - 6 * s,
                         wing_l=12, wing_r=12, el_l=96, el_r=96, ein_l=14, ein_r=14, wyaw=-4 * s, wroll=2 * s, lean=16, nod=-12, lift=0.02 * abs(k))
            else:
                f = q / 2.3 * 2 * math.pi
                s, k = math.sin(f), math.cos(f)
                g.update(hip_l=54 * s, hip_r=-54 * s, sh_l=-50 * s, sh_r=50 * s, el_l=88, el_r=88, wyaw=-8 * s, lean=10, nod=-8,
                         kn_l=12 + 80 * max(0.0, k), kn_r=12 + 80 * max(0.0, -k), lift=0.12 * abs(k) ** 1.3)
                if gait == 'panic':
                    w = math.sin(f * 2)
                    g.update(sh_l=168 + 14 * w, sh_r=168 - 14 * w, wing_l=14, wing_r=14, el_l=22, el_r=22, lean=6)
            for j, v in g.items():
                p[j] = mix(p[j], v, on)
        return p

    def _layer(self, name, t, t0, t1, o):
        """One action: its joints, and how strong it is now (0..1; a bit over 1 = it overshoots)."""
        u, left = t - t0, t1 - t
        on = pop(u / 0.24, 1.3) * smooth(left / 0.18) if left > 0 and u > 0 else 0.0
        h = o.get('hand', 'r')
        if name == 'wave':
            return on, {'sh_' + h: 4, 'wing_' + h: 112, 'tw_' + h: 0, 'el_' + h: 85, 'ein_' + h: -90, 'wroll': 3 if h == 'r' else -3,
                        'hroll': 7 if h == 'r' else -7, 'el_' + h + '+': 22 * math.sin(u * 13)}
        if name == 'point':
            s = 1 if h == 'l' else -1
            return on, {'sh_' + h: 90 + o['up'], 'wing_' + h: 0, 'tw_' + h: o['yaw'], 'el_' + h: 0, 'lean': 3, 'wyaw': -s * 8}
        if name == 'cheer':
            k = math.sin(u * 12)
            return on, {'sh_l': 172 + 8 * k, 'sh_r': 172 - 8 * k, 'wing_l': 10, 'wing_r': 10, 'el_l': 18, 'el_r': 18, 'lift': 0.1 * abs(k), 'nod': -8,
                        'kn_l': 30 * abs(k), 'kn_r': 30 * abs(k)}
        if name == 'shrug':
            return on, {'sh_l': 8, 'sh_r': 8, 'wing_l': 22, 'wing_r': 22, 'el_l': 88, 'el_r': 88, 'ein_l': -55, 'ein_r': -55, 'hroll': 11, 'wst': -3, 'nod': -4}
        if name == 'think':
            return on, {'sh_r': 50, 'tw_r': 18, 'wing_r': 0, 'el_r': 135, 'ein_r': 35, 'sh_l': 14, 'el_l': 70, 'ein_l': 70, 'nod': -3, 'hroll': -9, 'hyaw': 8}
        if name == 'facepalm':
            return on, {'sh_r': 52, 'tw_r': 18, 'wing_r': 0, 'el_r': 134, 'ein_r': 38, 'nod': 18, 'wst': 6}
        if name == 'scare':
            hop = max(0.0, math.sin(clamp(u / 0.34) * math.pi))
            k = math.sin(u * 46) * clamp(u / 0.3)
            return on, {'sh_l': 34 + 3 * k, 'sh_r': 34 - 3 * k, 'wing_l': 34, 'wing_r': 34, 'el_l': 75, 'el_r': 75, 'ein_l': 20, 'ein_r': 20, 'kn_l': 16, 'kn_r': 10, 'wst': -9, 'nod': 6, 'hip_l': 12, 'hip_r': -10, 'lift': 0.14 * hop, 'wroll': 1.4 * k}
        d = t1 - t0
        if name == 'nod':
            return on, {'nod+': 20 * max(0.0, math.sin(u * 14))}
        if name == 'no':
            return on, {'hyaw+': 26 * math.sin(u * 13), 'nod': 3}
        if name == 'bow':
            return on, {'lean': 38, 'nod': 12, 'sh_l': 4, 'sh_r': 4, 'wing_l': 0, 'wing_r': 0, 'el_l': 4, 'el_r': 4}
        if name == 'look_around':
            return on, {'hyaw+': 44 * math.sin(2 * math.pi * u / max(d, 0.8)), 'nod': -4}
        if name == 'cross':
            a = o['away']
            return on, {'sh_l': 70, 'sh_r': 76, 'wing_l': 4, 'wing_r': 4, 'tw_l': -30, 'tw_r': 30, 'el_l': 30, 'el_r': 26, 'ein_l': 80, 'ein_r': 84, 'nod': -9, 'hyaw': a,
                        'hroll': 5 if a >= 0 else -5, 'wst': -3}
        if name == 'clap':
            c = 40 + 32 * abs(math.sin(u * 9))
            return on, {'sh_l': 34, 'sh_r': 34, 'wing_l': 0, 'wing_r': 0, 'el_l': 72, 'el_r': 72, 'ein_l': c, 'ein_r': c, 'nod': -4}
        if name == 'hug':
            return on, {'sh_l': 74, 'sh_r': 74, 'wing_l': 12, 'wing_r': 12, 'el_l': 50, 'el_r': 50, 'ein_l': 55, 'ein_r': 55, 'lean': 6, 'hroll': 6,
                        'wyaw+': 4 * math.sin(u * 3)}
        if name == 'push':
            k = smooth((u - 0.15) / 0.12)
            return on, blend(dict(sh_l=30, sh_r=30, wing_l=0, wing_r=0, el_l=110, el_r=110, ein_l=12, ein_r=12, lean=-5, hip_l=0, hip_r=0, kn_l=10, kn_r=10),
                             dict(sh_l=90, sh_r=90, wing_l=0, wing_r=0, el_l=4, el_r=4, ein_l=0, ein_r=0, lean=16, hip_l=26, hip_r=-12, kn_l=20, kn_r=4), k)
        if name == 'pull':
            s = math.sin(u * 9)
            return on, {'sh_l': 58, 'sh_r': 58, 'wing_l': 0, 'wing_r': 0, 'el_l': 50, 'el_r': 50, 'ein_l': 16, 'ein_r': 16, 'lean': -14,
                        'hip_l': 24, 'hip_r': -6, 'kn_l': 6, 'kn_r': 26, 'lean+': 5 * s, 'el_l+': 14 * s, 'el_r+': 14 * s}
        if name == 'grab':
            b = math.sin(math.pi * clamp(u / d))
            return on, {'lean': 30 * b, 'nod': 8 * b, 'sh_' + h: 40 * b, 'wing_' + h: 0, 'el_' + h: 12, 'hip_l': 26 * b, 'hip_r': 26 * b,
                        'kn_l': 50 * b, 'kn_r': 50 * b}
        if name == 'kick':
            l, other = o['leg'], 'r' if o['leg'] == 'l' else 'l'
            k = smooth((u - 0.2) / 0.1)
            return on, blend({'hip_' + l: -20, 'kn_' + l: 85, 'hip_' + other: 0, 'kn_' + other: 14, 'lean': 5, 'sh_' + l: 24, 'sh_' + other: -16,
                              'wing_l': 2, 'wing_r': 2, 'el_l': 40, 'el_r': 40},
                             {'hip_' + l: 75, 'kn_' + l: 0, 'hip_' + other: 0, 'kn_' + other: 10, 'lean': -12, 'sh_' + l: -20, 'sh_' + other: 34,
                              'wing_l': 30, 'wing_r': 30, 'el_l': 30, 'el_r': 30}, k)
        if name == 'stomp':
            s = math.sin(u * 2 * math.pi * 2.4)
            return on, {'hip_l': 40 * max(0.0, s), 'hip_r': 40 * max(0.0, -s), 'kn_l': 70 * max(0.0, s), 'kn_r': 70 * max(0.0, -s),
                        'sh_l': -14, 'sh_r': -14, 'wing_l': 14, 'wing_r': 14, 'el_l': 20, 'el_r': 20,
                        'lean': 6, 'nod': 8, 'wroll+': 3 * s, 'hroll+': -4 * s}
        if name == 'cry':
            return on, {'sh_l': 52, 'sh_r': 52, 'tw_l': -16, 'tw_r': 16, 'wing_l': 0, 'wing_r': 0, 'el_l': 134, 'el_r': 134, 'ein_l': 40, 'ein_r': 40, 'nod': 20, 'lean': 8,
                        'lift': 0.015 * abs(math.sin(u * 8)), 'wst+': 3 * math.sin(u * 16)}
        if name == 'laugh':
            s = math.sin(u * 15)
            return on, {'sh_l': 10, 'sh_r': 10, 'wing_l': 4, 'wing_r': 4, 'el_l': 78, 'el_r': 78, 'ein_l': 70, 'ein_r': 70, 'lean': -9, 'nod': -14,
                        'lift': 0.035 * abs(s), 'wst+': 3 * s}
        if name == 'dance':
            s, c = math.sin(u * 2 * math.pi * 1.8), math.cos(u * 2 * math.pi * 1.8)
            return on, {'sh_l': 95 + 65 * s, 'sh_r': 95 - 65 * s, 'wing_l': 28, 'wing_r': 28, 'el_l': 55 - 35 * s, 'el_r': 55 + 35 * s,
                        'kn_l': 25 * max(0.0, s), 'kn_r': 25 * max(0.0, -s), 'wroll': 7 * s, 'hroll': -9 * s,
                        'lift': 0.05 * abs(c), 'hip_l': 14 * max(0.0, s), 'hip_r': 14 * max(0.0, -s), 'wyaw': 10 * s}
        if name == 'pose':
            return on, o['joints']
        if name == 'sit':
            drop = HIP - o['high']
            return smooth(u / 0.3) * smooth(left / 0.3), {'hip_l': 88, 'hip_r': 88, 'kn_l': 86, 'kn_r': 86, 'el_l': 30, 'el_r': 30, 'z': U / 2 - drop, 'sh_l': 34, 'sh_r': 34}
        return 0.0, {}

    def _jump(self, p, t, t0, o):
        """The jump works on the whole body: squat, stretch, fly, land, recover."""
        u, hi, air = t - t0, o['high'], o['air']
        squat = dict(hip_l=52, hip_r=48, kn_l=96, kn_r=92, sh_l=-44, sh_r=-44, el_l=20, el_r=20, lean=26)
        fly = dict(hip_l=34, hip_r=-8, kn_l=62, kn_r=40, sh_l=165, sh_r=165, el_l=18, el_r=18, wing_l=14, wing_r=14, nod=-6, lean=0)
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
            p['z'] += U / 2 * k
            p['twist'] = -90 * side * smooth(k)                      # it ends flat on its back, with the face towards the camera
            flail = math.sin(u * 22) * 18 * (1 - clamp(u / 0.8))
            for j, x in dict(wing_l=48 + flail, wing_r=34 - flail, hip_l=-2, hip_r=16, out_l=9, out_r=9, hyaw=62 * side).items():
                p[j] = mix(p[j], x, smooth(k))
        else:
            p['lean'] = -90 * k
            p['z'] += 0.2 * k
            for j, x in dict(wing_l=72, wing_r=72, hip_l=-2, hip_r=14, nod=14).items():
                p[j] = mix(p[j], x, smooth(k))
        p['_down'] = k

    def update(self, t):
        p = self._base(t)
        for t0, t1, hands, grip, scale in self.holds:
            k = smooth((t - t0) / 0.15 + (1 if t0 <= 0 else 0)) * (1 - smooth((t - t1) / 0.12))
            grip.scale = (max(1e-4, k * scale),) * 3
            if hands == 'both':
                for s in 'lr':
                    p['sh_' + s], p['wing_' + s] = mix(p['sh_' + s], 66, k), mix(p['wing_' + s], 0, k)
                    p['tw_' + s] = mix(p['tw_' + s], -20 if s == 'l' else 20, k)
                    p['el_' + s] = mix(p['el_' + s], 6, k)
            else:
                p['sh_' + hands] = mix(p['sh_' + hands], 82, k)
                p['el_' + hands] = mix(p['el_' + hands], 4, k)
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
        # the lowest corner of the legs touches the floor
        def reach_of(s):
            a, k = R(p['hip_' + s]), R(p['hip_' + s] - p['kn_' + s])           # the thigh, and the shin that bends back from it
            return KNEE * math.cos(a) + (HIP - KNEE) * math.cos(k) + U / 2 * abs(math.sin(k))
        reach = max(reach_of(s) for s in 'lr')
        down = p.get('_down', 0.0)
        sitting = min(p['hip_l'], p['hip_r']) > 60 and not down
        g = 0.0 if sitting else (reach - HIP) * (1 - down)
        b = J['body']
        b.location = (0, 0, p['z'] + p['lift'] + g)
        b.rotation_euler = (R(p['lean']) if down else 0, R(p['roll']), 0)
        s = p['sq']
        b.scale = (1 / math.sqrt(s), 1 / math.sqrt(s), s)
        J['hips'].rotation_euler = (0, 0, R(p.get('twist', 0.0)))
        J['waist'].rotation_euler = (R(p['wst'] + (0 if down else p['lean'])), R(p['wroll']), R(p['wyaw']))
        for k, side in (('l', 1), ('r', -1)):
            J['hip_' + k].rotation_euler = (R(-p['hip_' + k]), R(-side * p['out_' + k]), 0)
            J['sh_' + k].rotation_euler = (R(-p['sh_' + k]), R(-side * p['wing_' + k] * clamp(3 * math.cos(R(p['sh_' + k])), -1, 1)), R(p['tw_' + k]))
            bend = Matrix.Rotation(R(-side * p['ein_' + k]), 3, 'Z') @ Matrix.Rotation(R(-max(0.0, p['el_' + k])), 3, 'X')
            J['el_' + k].rotation_quaternion = bend.to_quaternion()
            J['kn_' + k].rotation_euler = (R(max(0.0, p['kn_' + k])), 0, 0)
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
        now = ([f for f in self.faces if f[0] <= t] or self.faces[:1])[-1]
        f = FACES[now[1]]
        q = (t * 0.31 + self.phase) % 1 / 0.31                       # everybody blinks now and then
        blink = q < 0.11 and f['eyes'] != 'joy' and not any(a <= t <= b for a, b in self.stares)
        blink = blink or any(a <= t <= b for a, b in self.blinks)
        open_ = None
        if any(a <= t <= b for a, b in self.talks):
            open_ = clamp(0.5 + 0.5 * math.sin(t * 23 + self.phase) * math.cos(t * 9.1))
        self.b.face(**f, look=self._look(t), blink=blink, open_=open_, k=mix(0.8, 1, pop((t - now[0]) / 0.16)))
