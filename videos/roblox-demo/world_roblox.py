"""The world of the example: one character changed, one effect and the test shots."""
from roblox_style import *

character('rosa', extra=['glasses'])           # a character that ships with the style, with one thing changed


def bread_rain(w, t0, n=16):
    """Loaves fall from t0 on, bounce once and stay on the floor. Everything comes from the time t."""
    r = rng('bread')
    for i in range(n):
        x, y, t = r.uniform(-2.2, 2.2), r.choice([-1.4, 1.5, 1.9]) + r.uniform(-0.2, 0.2), t0 + i * 0.1
        loaf, spin = w.prop('bread', yaw=r.uniform(0, 360), scale=1.25), r.uniform(-4, 4)

        def fall(now, loaf=loaf, x=x, y=y, t=t, spin=spin):
            s = now - t - 0.6                                  # seconds since it touched the floor
            z = 14 * s * s if s < 0 else max(0, 1.9 * s - 6 * s * s)
            loaf.location = (x, y, 0.12 + min(z, 9))
            loaf.rotation_euler.x = spin * min(0, s)
            loaf.hide_render = s < -0.7
        w.animate(fall)


@scene('test-cast')
def test_cast(w):
    w.place('street')
    names = ('nico', 'lola', 'beto', 'rosa', 'teo', 'maya', 'gus', 'ines')
    people = [w.actor(n, ((i % 4 - 1.5) * 1.6, 1.5 * (i // 4)), face='happy') for i, n in enumerate(names)]
    for i in range(4):
        w.cam(0.5 * i, people[i], 'full', az=-20, hide=people[4:])
        w.cam(2 + 0.5 * i, people[4 + i], 'full', az=-20, hide=people[:4])


@scene('test-rain')
def test_rain(w):
    w.place('street')
    n = w.actor('nico')
    bread_rain(w, 0.2)
    w.cam(0, n, 'full', room=0.6)
