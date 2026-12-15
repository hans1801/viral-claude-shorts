# Roblox-style (Blender): usage

![example storyboard](../../videos/roblox-demo/storyboard.png)

**Block people in a colorful 3D town.** Toy people made of blocks that bend at the elbows and knees, with mitten hands, shoes, painted clothes, chunky hair and a simple drawn face, that walk, jump and get scared; a wide camera that shows the whole body and the town, and one small word at a time in the middle. Everything is built with code in Blender, so each video can add its own characters, things and places.

**Good for:** stories told in first person ("in this town nobody can…"), jokes, mysteries, everyday situations with a twist.

**Not for:** diagrams, numbers or lots of text (use Flat 2D), machines in detail (use 3D).

The characters are original, and the style isn't affiliated with Roblox. Don't copy characters, clothes, faces or logos from existing games or brands.

**No script yet?** [SCRIPT.md](SCRIPT.md) has the formula of these stories and how to write one with the user.

## Steps for a video
Transcribe, analyze, world, scenes and storyboard are the same as in the other styles, with these changes:
- `scenes.json` says `"style": "roblox-style"` and `"fps": 24`
- the world goes in `videos/<topic>/world_roblox.py`
- the scenes go in `videos/<topic>/visuals_roblox.py`

**What's different: this style is reviewed in drafts.** The final is slow, so it's made once, at the end:
```bash
node core/storyboard.ts videos/<topic>
```
1. **Storyboard:** one picture per scene. Fix it until every panel is right.
```bash
node core/render.ts videos/<topic> --draft
```
2. **Draft:** the whole video in 540x960 with its audio, in `draft.mp4`. Look at frames of every shot yourself, fix and repeat.
```bash
node core/preview.ts videos/<topic>
```
3. **The user reviews the draft:** it opens in their video player, with the number of each scene in the corner (the same as in the storyboard), so they can say "in 6, …". Run it once per draft, when yours is ready to show: each one is kept as `drafts/draft-1.mp4`, `draft-2.mp4`… Every change the user asks for is made in a new draft, never in the final.
```bash
node core/render.ts videos/<topic> --approved
```
4. **Final:** 1080x1920 and without numbers, in `final.mp4`, **only when the user says the draft is approved**. If a scene changed after the last draft, it refuses and asks for a new draft.

Each scene is rendered on its own and kept. After a change, only the scenes it touches are rendered again: the scene's function, its words, or the pieces of the world it uses. Changing `engine/` renders everything again. Drafts and finals are kept apart, in `videos/<topic>/render/`.

## How it's written
`world_roblox.py` has the characters, things and places; `visuals_roblox.py` has one function per scene. The full example, with no voice, is `videos/roblox-demo/`.
```python
from roblox_style import *

@scene('jump')                                  # the id in scenes.json
def jump(w):
    w.place('street', time='day')
    up = w.K('jump')                            # the moment of that key
    n = w.actor('nico', (-2, 0), face='happy')  # who, where (x, y)
    n.walk((0, 0), 0, up - 0.4, yaw=0)
    n.jump(up)
    n.face('surprise', w.word('pan'))           # the moment that word is said
    w.cam(0, n, 'full', az=20)                  # each w.cam is a cut
    w.cam(up - 0.2, n, 'medium')
```
- **Times** are seconds from the start of the scene; `w.end` is its length.
- **Places** are `(x, y)`: x to the right, y away from the camera. An adult is about 1.9 tall.
- **Angles** are degrees. `yaw` 0 looks at the camera, 90 to the right of the frame, -90 to the left, 180 away.

### People
`w.actor(who, at, yaw, face)`: `nico`, `lola`, `beto`, `rosa`, `teo`, `maya`, `gus`, `ines`. With `at=(x, y, height)` it stands on something.

| order | what it does |
|---|---|
| `walk(to, t, dur, yaw, back=False)` | walks there; `back=True` walks backwards. Returns when it arrives |
| `run(to, t, dur, panic=False)` | runs; `panic` puts the arms up |
| `turn(yaw, t)`, `turn_to(other, t)` | turns the body |
| `look(side, up, t)` | head and eyes, from -1 to 1 |
| `face(name, t)` | `calm happy laugh sly surprise scared worried sad angry bored sleepy` |
| `talk(t0, t1)`, `blink(t, dur)`, `stare(t0, t1)` | moves the mouth, closes the eyes, doesn't blink |
| `jump(t, high, times)`, `fall(t, side)`, `sit(t, dur, high)` | whole body |
| `sneak(to, t, dur, yaw)` | walks on tiptoe, hands up in front: hiding, spying |
| `wave point scare cheer shrug think facepalm` | `(t, dur)`; `point` also takes `yaw` and `up` |
| `nod no bow look_around clap hug pull stomp cry laugh dance` | `(t, dur)`: yes and no with the head, thanks or sorry, searching, applause, a hug (the other one 0.9 in front), tugging, a tantrum, sobbing into the hands, laughing with the whole body, dancing |
| `cross(t, dur, away)` | arms crossed, chin up; `away` turns the head aside (about 30, for "hmph") |
| `push(t, dur)`, `kick(t, dur, leg)` | here `t` is the moment of the hit: the wind-up comes before |
| `grab(t, dur, hand)` | bends down and picks something up: `hold` the prop from `t + dur / 2` |
| `hold(thing, t, dur, hands)` | holds a prop in `'both'` hands, `'l'` or `'r'` |
| `pose(t, dur, **joints)` | your own pose (the joints are `ZERO` in `engine/actor.py`). `el_l`/`el_r` bend the elbows (90 = forearm forward), `ein_l`/`ein_r` turn that bend (90 = across the chest, -90 = outwards) and `kn_l`/`kn_r` bend the knees. The arms are short: the hands reach the chin from the side and meet in front of the chest, never further |

Your own character, or a change to one that exists:
```python
character('postman', skin='#e8ad84', hair=('flat', '#4a3328'), top=('jacket', '#eaf2fb', '#2f6fc4'),
          legs='#234a86', shoes='#2a211d', extra=['cap', 'mustache'], height=1.0)
```
- **hair:** `messy spikes curls bob long bun puffs flat sides none`
- **top:** `hoodie stripes overall suit apron dress vest jacket tee`
- **extra:** `glasses mustache beard tophat beanie cap sash backpack`, or your own with `@extra('name')`

**A creature** (a monster, a giant, an animal on two legs) is a character whose `@extra` takes the block body away and builds another one on the same joints, so it walks, points and holds things like everybody:
```python
import bpy

character('creature', skin='#343a52', hair=('none', '#343a52'), top=('tee', '#343a52', '#343a52'), legs='#343a52', shoes='#343a52',
          extra=['creature'], height=2.5)

@extra('creature')
def creature(b, head, torso):
    for o in list(b.root.children_recursive):
        if o.type == 'MESH':
            bpy.data.objects.remove(o)
    fur, eye, ink = mat('#343a52', noise=0.2), mat('#ffd84a', glow=1.6), mat('#14111a')
    box((0.7, 0.45, 0.8), fur, torso, (0, 0, 0.4), r=0.15)
    box((0.9, 0.65, 0.7), fur, head, (0, 0, 0.35), r=0.22, name='head')
    for k in 'lr':
        b.J['sh_' + k].location.x *= 0.72                                      # the body is narrower: the shoulders come in
        box((0.16, 0.16, 0.45), fur, b.J['sh_' + k], (0, 0, -0.12), r=0.06)    # upper arms hang from the shoulders
        box((0.16, 0.16, 0.5), fur, b.J['el_' + k], (0, 0, -0.22), r=0.06)     # forearms, from the elbows: they bend
        box((0.2, 0.24, 0.4), fur, b.J['hip_' + k], (0, 0, -0.18), r=0.07)     # thighs, from the hips
        box((0.2, 0.24, 0.4), fur, b.J['kn_' + k], (0, 0, -0.19), r=0.07)      # shins, from the knees
    lights = [flat(oval(0.24, 0.24), eye, head, (x, -0.335, 0.45)) for x in (-0.2, 0.2)]
    jaw = flat(oval(0.4, 0.14), ink, head, (0, -0.335, 0.17))

    def face(eyes, mouth, pupil=1.0, brow=None, look=(0, 0), blink=False, open_=None, k=1.0):
        kind = mouth in ('grin', 'smile', 'o')                                # happy, surprised… or not (the names are FACES in engine/cast.py)
        for e in lights:
            e.scale = (1, 1, 0.1 if blink else 1 if kind else 0.45)
        jaw.scale = (1, 1, 1 if kind else 0.3)
    b.face = face
```
For one that scares and turns out to be kind: long arms, claws, thin eyes and many teeth at first; big pupils, pink cheeks and ears down after. Keep the kind face for the moment of the twist.

### Places and things
- **Places:** `street` and `room`, with `time='day'`, `'sunset'` or `'night'`. In the street, people walk between y -1 and 1.
- **Things:** `w.prop(name, at, yaw, scale)`: `tree bush streetlamp fence bench cloud bread table sofa floorlamp !`
- **Effects:** `w.puff(at, t)` (dust), `w.show(thing, t0, t1)` (pops in and out), `w.shake(t, amount)`.
- **Your own** go in `world_roblox.py`, with the pieces of `engine/kit.py` (`box`, `ball`, `tube`, `flat`, `text`, `mat`). Fronts look to -y:
```python
@prop('mailbox')
def mailbox(g, color='#d9483b', **o):
    tube(0.05, 0.9, '#6e4a30', g, (0, 0, 0.45))
    box((0.3, 0.45, 0.3), color, g, (0, 0, 1.0), r=0.08)

@place('park')
def park(w, time='day'):
    light(time); ground(); backdrop(time)
    make('tree', (2, 3)); make('bench', (-1, 2))
```
- **Anything that moves** is a function of the time: `w.animate(lambda t: ...)`. The same `t` must always give the same picture: no clocks, and `rng('a name')` instead of `random`.
- **A wall** between the camera and the room disappears by itself if you add it with `w.wall(box(...), inside=(x, y))`.

### Camera
`w.cam(t, on, size, az, el, push, turn, room, hide, glide)`: a shot from `t` until the next one. It frames the subject on its own and follows it if it moves.
- **on:** an actor, a spot `(x, y, height)`, a function `t -> (x, y, height)`, or a list of them
- **size:** `wide full medium close xclose`. `full` (the whole body, a bit from above) is the normal one; each size has its own lens and height (`el`)
- **glide:** seconds. Instead of a cut, the camera travels from the last shot: from `wide` to `full`, or with somebody who walks
- **az:** the side it looks from: 0 the front, 90 the right, -90 the left. To see the face of somebody who looks to the left, use a negative `az`
- **push:** how much it moves in. **turn:** degrees it travels around. **room:** space above for a jump. **hide:** actors that aren't drawn in this shot (to look through somebody's eyes)

### Captions
They come from the voice, word by word, small and under the face: never write them by hand. The scene's `highlight` word is yellow. A video without a voice has no captions.

### Music
**Each video gets its own song.** `core/tune.ts` composes it from the video's name and its words: key, tempo, chords, tune, bass and instruments. It follows each scene's `mood`: sneaky most of the time, on tiptoes in the darkest moments and bright in the happy ones. It stays the same from draft to draft.
- **Another song:** `"music": { "seed": "2" }` in `scenes.json` (any other text gives another one). Do it when the user doesn't like the first.
- **Louder or softer:** `--music -10` in the render (the default here is -6).
- **The user's own:** `videos/<topic>/own-music.mp3`. Never download a known song to use it, unless the user asks and its license allows it.

## What makes it work
- **A cut every 1 to 2 seconds**, on the word that brings something new, or a `glide` while it's the same place.
- **The whole body and the place, most of the time.** `wide` when a place or a crowd appears, `full` and `medium` for the story, and `close` or `xclose` only for a fright or the punchline, never two in a row.
- **The body tells it, not only the face.** Each scene's key word gets a movement (a nod, a push, a stomp…), and whoever listens reacts. A face change alone reads as standing still.
- **People in the background** doing what the story says. An empty town only when it has to be scary.
- **The story is understood without sound.** Each action starts on its word.
- **Stage it on a line:** two people talking stand 1.7 apart or more (they are 1.5 wide from shoulder to shoulder). With `az` between 20 and 45 you see faces and movement at once.
- **Night:** give the important things their own light (`lamp`), or something that glows.
- **Read the `check` lines** of the storyboard and the draft: a face hidden behind something, somebody out of the safe zone or inside somebody else. Then look at the pictures yourself: the checks don't see everything.

## Speed
Measured on a Mac with an M1 Max, three Blenders at a time: a 57 s story takes about 3 min 15 s in draft, and an 11.5 s one about 1 min in draft and 4 min in final. After a change, only the scenes it touches: 10 to 50 s each in draft.

## Without voice (a quick test)
Give `"duration"`, each scene's `"t0"` and each key's `"t"` in seconds. The draft comes out without sound.
