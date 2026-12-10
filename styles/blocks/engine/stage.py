"""One scene: the w that every @scene function receives. It places people and things, aims the camera, writes the captions
and checks each shot (faces hidden, people cut off or standing inside each other)."""
import math

import bpy
from mathutils import Vector

import places
from actor import Actor
from kit import clamp, empty, mat, mix, pop, smooth, text

SCENES = {}
W, H = 1080, 1920
SAFE = dict(left=80, right=1000, top=160, bottom=1600)      # the same zone as core/style.ts
CAPTION_Y = {'close': 1440, 'xclose': 1440}                  # captions: small, at 1230 (the belly or the legs) and lower in close shots, under the chin
SENSOR = 24.0
# size: (lens, how much of the person is seen from the top, where the top and the bottom of that land in the frame, how high the camera looks from)
SIZES = {'wide': (22, 1.0, 640, 1260, 20), 'full': (26, 1.0, 540, 1480, 12), 'medium': (30, 0.8, 500, 1640, 8), 'close': (38, 0.5, 440, 1680, 4), 'xclose': (50, 0.36, 400, 1500, 2)}


def scene(name):
    """@scene('id'): the function that stages the scene of scenes.json with that id."""
    def add(fn):
        SCENES[name] = fn
        return fn
    return add


class World:
    def __init__(self, sc, fps):
        self.scene, self.fps = sc, fps
        self.end = sc['t1']                                  # every time in here is in seconds from the start of the scene
        self.actors, self.shots, self.movers, self.shakes, self.walls = [], [], [], [], []
        cam = bpy.data.cameras.new('cam')
        cam.sensor_fit, cam.sensor_height, cam.sensor_width = 'VERTICAL', SENSOR, SENSOR
        cam.clip_start, cam.clip_end = 0.04, 400
        self.cam_o = bpy.data.objects.new('cam', cam)
        bpy.context.scene.collection.objects.link(self.cam_o)
        bpy.context.scene.camera = self.cam_o
        self.caps = []

    # ------------------------------------------------------------------ time
    def K(self, key):
        """The moment of one of the scene's keys."""
        for k in self.scene['keys']:
            if k['id'] == key:
                return k['t']
        raise ValueError('scene %s has no key %r' % (self.scene['id'], key))

    def word(self, w, n=0):
        """The moment a word is said in this scene (n: which one, if it's said more than once)."""
        plain = lambda s: ''.join(c for c in s.lower() if c.isalnum())
        hits = [x['t0'] for x in self.scene['words'] if plain(x['w']) == plain(w)]
        if n >= len(hits):
            raise ValueError('scene %s never says %r (it says: %s)' % (self.scene['id'], w, ' '.join(x['w'] for x in self.scene['words'])))
        return hits[n]

    # ------------------------------------------------------------------ what's in it
    def place(self, name, **options):
        if name not in places.PLACES:
            raise ValueError('there is no place %r (there are: %s). Add it with @place(%r)' % (name, ', '.join(places.PLACES), name))
        return places.PLACES[name](self, **options)

    def actor(self, who, at=(0, 0), yaw=0, face='calm', uid=None):
        a = Actor(self, who, at, yaw, face, uid or '%s_%d' % (who, len(self.actors)))
        self.actors.append(a)
        return a

    def prop(self, name, at=(0, 0, 0), yaw=0, scale=1.0, **options):
        return places.make(name, at, yaw, scale, **options)

    def animate(self, fn):
        """fn(t) runs on every frame: move anything from the time."""
        self.movers.append(fn)
        return fn

    def show(self, thing, t0=0.0, t1=99.0):
        """A thing that pops in at t0 and is gone after t1."""
        s = tuple(thing.scale)

        def fn(t):
            k = pop((t - t0) / 0.2) if t >= t0 else 0.0
            k *= 0.0 if t >= t1 else 1.0
            thing.scale = [max(1e-4, x * k) for x in s]
        return self.animate(fn)

    def wall(self, thing, inside):
        """A wall that disappears when the camera is behind it. inside: the direction (x, y) of the room, seen from the wall."""
        self.walls.append((thing, inside))
        return thing

    def puff(self, at, t, n=9, size=0.34, color='#f2e6d0'):
        """A puff of dust: landings, falls, things that appear."""
        from kit import ball, rng
        r = rng('puff', self.scene['id'], t, at)
        m = mat(color, 0.95)
        for i in range(n):
            a, v, s = 2 * math.pi * i / n + r.random(), r.uniform(0.6, 1.15), r.uniform(0.6, 1.1) * size
            o = ball(0.1, m, at=(*at, 0)[:3])

            def fn(x, o=o, a=a, v=v, s=s):
                u = (x - t) / 0.55
                on = 0 <= u <= 1
                d = v * (1 - (1 - clamp(u)) ** 3)
                o.location = (at[0] + math.cos(a) * d, at[1] + math.sin(a) * d * 0.7, (at[2] if len(at) > 2 else 0) + 0.12 + 0.4 * clamp(u) * v)
                o.scale = (max(1e-4, s * math.sin(math.pi * clamp(u) ** 0.5) if on else 0),) * 3
            self.animate(fn)

    # ------------------------------------------------------------------ camera
    def cam(self, t, on, size='full', az=0, el=None, push=0.1, turn=5.0, follow=None, room=0.0, side=0.0, hide=(), glide=0.0):
        """A shot that starts at t and lasts until the next one.
        on: who or what it frames: an actor, a place (x, y, height), a function t -> (x, y, height), or a list of them.   size: wide, full, medium, close, xclose
        az: the side it looks from (0 = front, 90 = from the right of the set)   el: how high (each size has its own)   push: how much it moves in (- = out)
        turn: degrees it travels around   room: extra space above (for a jump)   side: moves the subject sideways in the frame, -1 .. 1
        hide: actors that aren't drawn in this shot (to see through somebody's eyes, hide them)
        glide: instead of a cut, the camera travels here from the last shot in this many seconds"""
        if size not in SIZES:
            raise ValueError('there is no size %r (there are: %s)' % (size, ', '.join(SIZES)))
        on = list(on) if isinstance(on, list) else [on]
        self.shots.append(dict(t=t, on=on, size=size, az=az, el=SIZES[size][4] if el is None else el, push=push, turn=turn, follow=follow, room=room, side=side, hide=list(hide), glide=glide))
        self.shots.sort(key=lambda s: s['t'])

    def shake(self, t, amount=1.0):
        """The camera shakes: a hit, a fall, a fright."""
        self.shakes.append((t, amount))

    def _subject(self, s, t):
        """The box to frame: center, width across the frame and height."""
        part = SIZES[s['size']][1]
        az = math.radians(s['az'])
        right = (math.cos(az), math.sin(az))
        tops, lows, us, vs = [], [], [], []
        for o in s['on']:
            if callable(o):                                    # something that moves: t -> (x, y, height)
                o = o(t)
            if isinstance(o, Actor):
                (x, y), top = o.pos(t), o.top
                half = {'wide': 0.8, 'full': 0.8, 'medium': 0.52, 'close': 0.36, 'xclose': 0.3}[s['size']] * o.size
                low = top * (1 - part)
                down = [a for a in o.acts if a[0] == 'fall' and a[1] + 0.2 <= t <= a[2]]
                if down:                                       # somebody on the floor
                    top, low, half = 0.95 * o.size, 0.0, 1.1 * o.size
                    x += 0.95 * o.size * down[0][3]['side']
            else:
                x, y = o[0], o[1]
                top = o[2] if len(o) > 2 else 2.0
                half, low = 0.45, top * (1 - part)
            if isinstance(o, Actor):
                top, low = top + o.floor, low + o.floor
            u = x * right[0] + y * right[1]
            us += [u - half, u + half]
            vs.append(-x * right[1] + y * right[0])
            tops.append(top)
            lows.append(low)
        u, v = (min(us) + max(us)) / 2, sum(vs) / len(vs)
        return (u * right[0] - v * right[1], u * right[1] + v * right[0]), max(us) - min(us), min(lows), max(tops) + s['room']

    def _camera(self, t):
        if not self.shots:
            raise ValueError('scene %s has no camera: add w.cam(0, actor)' % self.scene['id'])
        i = max([0] + [k for k, s in enumerate(self.shots) if s['t'] <= t + 1e-4])
        s = self.shots[i]
        pos, tgt, lens = self._view(i, t)
        o = self.cam_o
        o.location = pos
        o.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()
        o.data.lens = lens
        return s

    def _view(self, i, t):
        """Where the camera of shot i is at t, where it looks and its lens."""
        s = self.shots[i]
        t1 = self.shots[i + 1]['t'] if i + 1 < len(self.shots) else self.end
        u = clamp((t - s['t']) / max(0.1, t1 - s['t']))
        # the size of the shot is the same from start to end; the camera travels with whoever moves
        marks = [s['t'] + (t1 - s['t']) * k / 8 for k in range(9)]
        boxes = [self._subject(s, m) for m in marks]
        wide = max(b[1] for b in boxes)
        low, top = min(b[2] for b in boxes), max(b[3] for b in boxes)
        xs, ys = [b[0][0] for b in boxes], [b[0][1] for b in boxes]
        moved = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
        fallen = any(isinstance(o, Actor) and any(a[0] == 'fall' and a[1] < t1 and a[2] > s['t'] for a in o.acts) for o in s['on'])
        if s['follow'] is False or moved < 0.35 or (fallen and s['follow'] is None):
            az = math.radians(s['az'])                          # it stays still: everything the subject does has to fit
            u0 = [x * math.cos(az) + y * math.sin(az) for x, y in zip(xs, ys)]
            lo, hi = min(q - b[1] / 2 for q, b in zip(u0, boxes)), max(q + b[1] / 2 for q, b in zip(u0, boxes))
            v0, wide = sum(-x * math.sin(az) + y * math.cos(az) for x, y in zip(xs, ys)) / 9, hi - lo
            c = ((lo + hi) / 2 * math.cos(az) - v0 * math.sin(az), (lo + hi) / 2 * math.sin(az) + v0 * math.cos(az))
        else:
            near = [self._subject(s, clamp(t + d, s['t'], t1))[0] for d in (-0.2, -0.1, 0, 0.1, 0.2)]
            c = (sum(p[0] for p in near) / 5, sum(p[1] for p in near) / 5)
        lens, part, first, bottom, _ = SIZES[s['size']]
        tall = bottom - first
        ppu = min(tall / (top - low), (SAFE['right'] - SAFE['left']) / wide)      # pixels per unit at the subject
        dist = lens / SENSOR * H / ppu
        # it opens moving, slows down and never stops
        dist *= 1 + s['push'] * (1 - u) + (0 if s['glide'] else 0.09 * math.exp(-(t - s['t']) * 6))
        az, el = math.radians(s['az'] + s['turn'] * (u - 0.5)), math.radians(s['el'])
        # a group (small, because it's wide) sits around the middle of the frame
        head = first + 0.5 * (tall - (top - low) * ppu)
        mid = top - (H / 2 - head) / ppu
        tgt = Vector((c[0], c[1], mid))
        off = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * dist
        pos = tgt + off
        pos.z = max(pos.z, 0.22)
        sway = Vector((math.sin(t * 0.9) * 0.006, 0, math.sin(t * 1.3 + 1) * 0.005)) * dist * 0.5
        jolt = Vector((0, 0, 0))
        for t0, a in self.shakes:
            if 0 <= t - t0 < 0.5:
                k = a * math.exp(-(t - t0) * 9) * 0.012 * dist
                jolt += Vector((math.sin((t - t0) * 71) * k, 0, math.cos((t - t0) * 83) * k))
        rgt = Vector((math.cos(az), math.sin(az), 0))
        pos += sway + jolt
        slide = rgt * (s['side'] * 250 / ppu)
        pos, tgt = pos - slide, tgt - slide + jolt * 0.4
        if s['glide'] and i and t < s['t'] + s['glide']:
            a, b, c = self._view(i - 1, t)
            k = smooth((t - s['t']) / s['glide'])
            pos, tgt, lens = a.lerp(pos, k), b.lerp(tgt, k), mix(c, lens, k)
        return pos, tgt, lens

    # ------------------------------------------------------------------ captions: one word at a time, small, in the middle (tiny words join the next one)
    def captions(self, words, strong=()):
        plain = lambda s: ''.join(c for c in s.lower() if c.isalnum())
        strong = {plain(x) for x in strong}
        groups = []
        for w in words:
            shown = w['w'].strip('.,;:…«»"“”()—-')
            if not shown:
                continue
            g = groups[-1] if groups else None
            if g and len(g['last']) <= 3 and g['n'] < 3 and len(g['text']) + len(shown) < 14 and not g['stop'] and w['t0'] - g['t1'] < 0.25:
                g.update(text=g['text'] + ' ' + shown, last=shown, n=g['n'] + 1, t1=w['t1'], hot=g['hot'] or plain(w['w']) in strong)
            else:
                groups.append(dict(text=shown, last=shown, n=1, t0=w['t0'], t1=w['t1'], hot=plain(w['w']) in strong))
            groups[-1]['stop'] = w['w'][-1] in '.,;:…?!»'
        dark, white, hot = mat('#14101c', glow=1.0), mat('#ffffff', glow=1.0), mat('#ffd928', glow=1.0)
        for i, g in enumerate(groups):
            nxt = groups[i + 1]['t0'] if i + 1 < len(groups) else 99
            rig = empty('caption', self.cam_o)
            face = text(g['text'], hot if g['hot'] else white, rig, rot=(0, 0, 0), size=1.0)
            edge = text(g['text'], dark, rig, (0, -0.035, -0.0004), (0, 0, 0), 1.0, outline=0.062)
            bpy.context.view_layer.update()
            for o in (face, edge):
                o.visible_shadow = False
                o.visible_diffuse = o.visible_glossy = False
            width = max(0.2, face.dimensions.x)
            self.caps.append((max(0, g['t0'] - 0.03), min(nxt - 0.03, g['t1'] + 0.35), rig, min(128, 860 / width)))

    def _captions(self, t, s):
        d, lens, y = 0.1, self.cam_o.data.lens, CAPTION_Y.get(s['size'], 1230)
        px = d * SENSOR / lens / H
        for t0, t1, rig, size in self.caps:
            on = t0 <= t < t1
            rig.location = (0, (H / 2 - y) * px, -d)
            rig.scale = ((size * px * mix(0.72, 1, pop((t - t0) / 0.13, 2.2)),) * 2 + (1,)) if on else (0, 0, 0)

    # ------------------------------------------------------------------ the whole scene at one moment
    def update(self, t):
        for a in self.actors:
            a.update(t)
        for fn in self.movers:
            fn(t)
        s = self._camera(t)
        for a in s['hide']:
            a.b.root.scale = (1e-4,) * 3
        eye = self.cam_o.location
        for o, (ix, iy) in self.walls:
            o.hide_render = o.hide_viewport = (eye.x - o.location.x) * ix + (eye.y - o.location.y) * iy < 0.25
        self._captions(t, s)
        return s

    def measure(self):
        """How tall each character is with its hair and hat (the camera needs it)."""
        for a in self.actors:
            a.update(0.0)
        bpy.context.view_layer.update()
        for a in self.actors:
            a.top = 1.3 * a.size
            base = a.b.root.matrix_world.translation.z
            for o in a.b.J['head'].children_recursive:
                if o.type == 'MESH':
                    a.top = max(a.top, min(2.5 * a.size, max((o.matrix_world @ Vector(c)).z for c in o.bound_box) - base))
            a.top = min(a.top, 2.5 * a.size)

    def check(self, t, s):
        """Problems a person would see in this frame."""
        from bpy_extras.object_utils import world_to_camera_view
        sc, out = bpy.context.scene, []
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        eye = self.cam_o.matrix_world.translation
        for a in s['on']:
            person = isinstance(a, Actor)
            if not person:
                x, y, top = (*(a(t) if callable(a) else a), 2.0)[:3]
            head = a.b.J['head'].matrix_world @ Vector((0, 0, 0.24)) if person else Vector((x, y, top * 0.8))
            name, size = (a.id, a.size) if person else ('what the camera looks at', 1.6)
            p = world_to_camera_view(sc, self.cam_o, head)
            x, y = p.x * W, (1 - p.y) * H
            if not SAFE['left'] - 20 < x < SAFE['right'] + 20 or not SAFE['top'] < y < SAFE['bottom']:
                out.append('%s: the head is out of the safe zone (x %d, y %d)' % (name, x, y))
            if person and self.caps:
                up = world_to_camera_view(sc, self.cam_o, a.b.J['head'].matrix_world @ Vector((0, 0, 0.0)))
                line = CAPTION_Y.get(s['size'], 1230)
                if y < line + 40 and (1 - up.y) * H > line - 40:
                    out.append('%s: the caption covers the face' % name)
            d = head - eye
            hit, loc, n, i, o, m = sc.ray_cast(dg, eye + d.normalized() * 0.2, d.normalized(), distance=d.length)
            while o is not None and o.name.startswith('text'):
                hit, loc, n, i, o, m = sc.ray_cast(dg, loc + d.normalized() * 0.01, d.normalized(), distance=d.length)
            while o is not None and o.parent is not None:
                o = o.parent
            if hit and not (person and o is a.b.root) and (loc - head).length > 0.5 * size:
                out.append('%s: hidden behind %s' % (name, o.name if o else '?'))
        for i, a in enumerate(self.actors):
            for b in self.actors[i + 1:]:
                if abs(a.floor - b.floor) < 1 and a.touches(b, t):
                    out.append('%s and %s stand inside each other' % (a.id, b.id))
        return out
