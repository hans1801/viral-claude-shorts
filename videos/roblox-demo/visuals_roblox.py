"""One function per scene of scenes.json: it places the people, gives them orders and aims the camera."""
from roblox_style import *


@scene('jump')
def jump(w):
    w.place('street')
    up, rain = w.K('jump'), w.K('rain')
    n = w.actor('nico', (-2.2, 0), face='happy')
    n.walk((0, 0), 0, up - 0.35, yaw=0)
    n.jump(up)
    n.face('laugh', up)
    n.face('surprise', rain + 0.2)
    n.look(0, 1, rain + 0.1)
    n.face('happy', rain + 0.9)
    n.cheer(rain + 0.9, 1.5)
    w.puff((0, 0), up + 0.66)
    for who, x in (('lola', -1.6), ('gus', 1.6)):
        a = w.actor(who, (x, 1.5), face='surprise')
        a.turn_to(n, 0.1)
        a.turn(0, rain + 0.3)
        a.face('laugh', rain + 0.4)
        a.cheer(rain + 0.5, 2)
    bread_rain(w, rain - 0.5)
    w.cam(0, n, 'full', az=48, room=0.1)
    w.cam(up - 0.3, n, 'full', room=0.7)
    w.cam(rain + 0.3, list(w.actors), 'full', push=0.1)


@scene('home')
def home(w):
    w.place('room')
    c = w.K('cheer')
    n = w.actor('nico', (-0.85, 0), 10, 'happy')
    n.hold('bread')
    a = w.actor('lola', (0.95, 0.1), -20, 'happy')
    a.face('laugh', c)
    a.cheer(c, 2)
    w.cam(0, n, 'medium', az=12)
    w.cam(c - 0.1, [n, a], 'full', push=0.1)
