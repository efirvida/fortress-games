"""The scenes of La Fortaleza, painted from its descriptions.

    python art/fortaleza.py pictures [SCENE...]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from paint import X, Y, Scene, fbm, glow, h, mask, noise, ramp, room, sky, w

SCENES = {}
#: Who may be gone for good, and from where: those scenes are painted twice.
DWELLERS = {
    "calabozos": "esqueleto",
    "centro_de_los_pulmones": "centro_pulmones",
    "centro_del_cerebro": "centro_cerebro",
    "centro_del_corazon": "centro_corazon",
    "centro_del_estomago": "centro_estomago",
    "sala_de_la_arana": "arana",
    "sala_de_la_bailarina": "bailarina",
    "sala_de_lobos": "lobo",
    "sala_del_minotauro": "minotauro",
}
gone = False
A = np.array


def still(s):
    """An organ that lives no more: neither moves nor has colour."""
    s.moving.clear()
    s.after.clear()
    s.base = s.base.mean(-1, keepdims=True) * .55 + s.base * .2
    s.lights = [(x, y, size, A(c) * .4, 0) for x, y, size, c, _ in s.lights]
    s.shine = s.shine * A(.25)
    return s


def scene(function):
    SCENES[function.__name__] = function
    return function


def door(s: Scene, x, base, half, top, colour, bar=(24, 18, 16), frame=(70, 62, 62), knob=(230, 190, 90)):
    s.put(lambda b: b.arch(x, top - .9, base, half + .9), frame)
    s.put(lambda b: b.arch(x, top, base, half), A(colour) * (.75 + .4 * noise(3, .9, 9))[..., None])
    s.put(lambda b: [b.box(x - half, y, x + half, y + .45) for y in (top + half + 1, base - 2)], bar)
    s.put(lambda b: b.oval(x + half * .6, (top + base) / 2 + 1, .4), knob)


def skeleton(s: Scene, x, y, k=1.0, colour=(196, 186, 160)):
    s.put(lambda b: [b.oval(x, y, 1.7 * k, 1.5 * k), b.box(x - .9 * k, y + 1 * k, x + .9 * k, y + 2.2 * k)], colour)
    s.put(lambda b: [b.oval(x - .7 * k, y, .45 * k), b.oval(x + .7 * k, y, .45 * k),
                     b.oval(x, y + .9 * k, .22 * k)], (20, 14, 14))
    s.put(lambda b: [b.line((x, y + 2 * k), (x + 1 * k, y + 7 * k), width=.4 * k)]
          + [b.line((x - 2 * k + i * .2, y + 3 * k + i * k), (x + .4, y + 2.7 * k + i * k),
                    (x + 2.4 * k, y + 3.3 * k + i * k), width=.3 * k) for i in range(4)]
          + [b.line((x + k, y + 7 * k), (x + 5 * k, y + 7.4 * k), (x + 9 * k, y + 7 * k), width=.4 * k)], colour)


def flesh(seed, warm=(150, 44, 46), deep=(46, 8, 18), scale=9.0, dy=0.0):
    n = fbm(seed, scale, scale * .6, dy=dy)
    veins = np.abs(fbm(seed + 9, scale * 1.6, scale) - .5) * 22
    return ramp(n * 1.4 - .2, (0, deep), (.6, warm), (1, (214, 104, 92))) * (.55 + .45 * np.clip(veins, 0, 1))[..., None]


@scene
def el_exterior_de_la_fortaleza():
    s = sky(1, (0, (14, 10, 30)), (.45, (60, 18, 48)), (.75, (150, 38, 42)), (1, (236, 112, 52)),
            clouds=(70, 34, 56))
    s.base = s.base + glow(76, 9, 8) * A([90, 70, 60])
    s.base = s.base * (1 - mask(lambda b: b.oval(76, 9, 3.4), .05)) + A([255, 236, 196]) * mask(lambda b: b.oval(76, 9, 3.4), .05)
    s.put(lambda b: b.poly((0, 30), (12, 25), (24, 29), (40, 24), (58, 28), (72, 23), (86, 27), (96, 24), (96, 40), (0, 40)), (50, 22, 44), .2)

    def tower(b, x0, x1, top):
        b.box(x0, top, x1, 34)
        b.box(x0 - 1, top, x1 + 1, top + 1.6)
        for i in range(0, int(x1 - x0 + 2), 2):
            b.box(x0 - 1 + i, top - 1.6, x0 + .1 + i, top)

    stone = (.75 + .5 * noise(21, 1.6, .8))[..., None] * (1 + .5 * (np.sin(Y * 5.2) > .93))[..., None]
    s.put(lambda b: [tower(b, 27, 32, 13), tower(b, 62, 66, 11)], A([30, 15, 34]) * stone)
    s.put(lambda b: [tower(b, 40, 54, 2), tower(b, 33, 39, 9), tower(b, 56, 61, 7), b.box(30, 21, 64, 34)]
          + [b.box(30 + i * 2, 19.6, 31.1 + i * 2, 21) for i in range(17)],
          (A([19, 11, 25]) + np.clip((X - 38) / 40, 0, 1)[..., None] * A([26, 10, 10])) * stone)
    door(s, 47, 34, 3.6, 23, (112, 62, 30), frame=(56, 38, 46))
    for x in (40.5, 53.5):
        s.torch(x, 25.5, 6, (1.6, .8, .3))
        s.add(glow(x, 26, 4.5) * A([90, 44, 12]))
    grass = noise(31, .7, .5)
    s.put(lambda b: b.poly((0, 33), (30, 33.6), (64, 33.4), (96, 32.4), (96, 40), (0, 40)),
          ramp((Y - 32) / 8, (0, (40, 38, 30)), (1, (10, 13, 12))) * (.6 + .8 * grass)[..., None])
    s.put(lambda b: b.poly((43.6, 34), (50.4, 34), (62, 40), (32, 40)),
          ramp((Y - 33) / 7, (0, (128, 84, 58)), (1, (50, 38, 40))) * (.75 + .5 * noise(8, 1.4, .5))[..., None], .1)
    s.put(lambda b: [b.poly((9.3, 38), (11.2, 24), (14.4, 24), (16.8, 38)), b.poly((12, 27), (4, 18), (5, 17.5), (13.5, 25)),
                     b.poly((13, 26), (21, 17), (22, 18), (14, 28))], A([30, 19, 20]) * (.6 + .9 * noise(4, .5, 5))[..., None])
    leaf = fbm(12, 2.2, 1.8)
    crown = mask(lambda b: [b.oval(*q) for q in ((12, 13, 9, 6.5), (4, 18, 6.5, 5), (20, 18, 6.5, 4.6), (12, 19, 8, 4.4))], .5)
    s.put(crown * np.clip((leaf - .32) * 9, 0, 1)[..., None],
          ramp(leaf + (X - 12) / 60 - (Y - 14) / 50, (.3, (11, 18, 16)), (.6, (34, 48, 26)), (.9, (128, 98, 44))))

    def lightning(image, t):
        f = {5: 1.0, 6: .3, 7: .7}.get(round(t * 12), 0) * .8
        light = np.clip(1.15 - Y / 40, 0, 1)[..., None] * (1 - s.front * .72)
        return image + light * A([150, 150, 215]) * f

    s.after.append(lightning)
    return s


@scene
def patio_interior():
    s = sky(4, (0, (18, 22, 38)), (.6, (48, 56, 74)), (1, (96, 92, 96)), clouds=(50, 54, 70))
    s.put(lambda b: b.box(0, 0, 96, 40), ramp(fbm(7, 7, 5) * 1.2 - (Y / 70), (0, (10, 18, 16)), (.6, (26, 42, 32)), (1, (60, 74, 58))), .1, .8)
    ground = A([92, 62, 34]) * (.45 + .9 * noise(6, .9, .45))[..., None]
    s.put(lambda b: b.poly((0, 27), (96, 27), (96, 40), (0, 40)), ground, .3)
    leaves = np.random.default_rng(3)
    s.put(lambda b: [b.oval(leaves.random() * 96, 28 + leaves.random() * 12, .5, .22) for _ in range(260)], (166, 92, 38), 0, .8)
    for i in range(13):                        # the snail: columns on a spiral
        a, r = i * .62 + .4, 47 - i * 3.2
        x, base = 48 + np.cos(a) * r, 29.5 + np.sin(a) * r * .2
        half = .7 + max(base - 24, 0) * .16
        shine = np.exp(-((X - x + half * .4) / (half * .35)) ** 2)[..., None]
        s.put(lambda b: b.box(x - half, -1, x + half, base), A([20, 20, 26]) + shine * A([92, 96, 112]))
        s.put(lambda b: [b.box(x - half * 1.5, base - half * .8, x + half * 1.5, base)], (44, 44, 52))
        s.put(lambda b: b.oval(x + 2, base + .3, half * 3, .5), (20, 14, 10), .3, .5)
    s.put(lambda b: b.box(0, -1, 96, 6), ramp(fbm(17, 4, 3), (.3, (6, 12, 10)), (.8, (24, 40, 28))), 2.2, .9)
    s.ambient = (.95, .95, 1.0)
    return s.dust(5, 26, (150, 84, 34), rise=-14, size=.28)


@scene
def biblioteca():
    s = room((88, 58, 36), (92, 52, 34), (48, 32, 24), stone=False, tiles=True, back=.42)
    chance = np.random.default_rng(12)

    def shelf(x0, x1, y0, y1, k):
        rows = 6
        for r in range(rows):
            top = lambda x, r=r: np.interp(x, [x0, x1], [y0[0] + (y0[1] - y0[0]) * r / rows, y1[0] + (y1[1] - y1[0]) * r / rows])
            x = x0
            while x < x1 - .1:
                size = np.interp(x, [x0, x1], k)
                wide = size * (.6 + .6 * chance.random())
                a, c = top(x), top(x) + (np.interp(x, [x0, x1], [y0[1] - y0[0], y1[1] - y1[0]]) / rows)
                tall = (c - a) * (.66 + .22 * chance.random())
                hue = [(122, 34, 30), (44, 70, 58), (150, 110, 58), (58, 46, 88), (92, 60, 36), (160, 146, 116), (36, 52, 84)][chance.integers(7)]
                yield (x, c - tall, min(x + wide * .92, x1), c - .12 * size, A(hue) * (.7 + .5 * chance.random()))
                x += wide

    blocks = [*shelf(1, 27.6, (-14, 39), (2.2, 27.4), (2.3, .75)), *shelf(28.6, 67.4, (10.2, 26.2), (10.2, 26.2), (.85, .85)),
              *shelf(68.4, 95, (2.2, 27.4), (-14, 39), (.75, 2.3))]
    s.put(lambda b: [b.poly((0, -15), (28, 2), (28, 28), (0, 41)), b.box(28, 9.6, 68, 26.6), b.poly((96, -15), (68, 2), (68, 28), (96, 41))], (34, 21, 15))
    tones = {}
    for x0, y0, x1, y1, c in blocks:
        tones.setdefault(tuple((c // 12 * 12).astype(int)), []).append((x0, y0, x1, y1))
    for c, boxes in tones.items():
        s.put(lambda b: [b.box(*q) for q in boxes], c)
    s.put(lambda b: [b.box(x1 - .22, y0 - .5, x1, y0 + 1.1) for x0, y0, x1, y1, c in blocks[::3]], (226, 220, 204))   # the napkins
    s.put(lambda b: [b.poly((34, 30), (62, 30), (67, 34), (29, 34)), b.box(30, 34, 32, 40), b.box(64, 34, 66, 40)], (104, 62, 34))
    s.put(lambda b: b.poly((29, 34), (67, 34), (67, 35), (29, 35)), (66, 38, 22))
    s.put(lambda b: [b.poly((42, 31), (47.8, 30.6), (47.8, 33), (41, 33.4)), b.poly((48.2, 30.6), (54, 31), (55, 33.4), (48.2, 33))], (228, 214, 180))
    s.put(lambda b: b.box(58.6, 28, 59.6, 31.6), (222, 210, 180))
    s.torch(59.1, 27, 20, (1.7, 1.05, .5))
    return s.light(16, 12, 16, (.7, .42, .2)).light(80, 12, 16, (.7, .42, .2)).dust(2, 30, (120, 90, 50), 5, .11)


@scene
def pasillo():
    s = room((96, 88, 92), (80, 70, 70), back=.2, seed=6)
    s.put(lambda b: b.arch(48, 13.4, 21.4, 2.3), (120, 116, 118))
    for x, half, top, base, c in ((22, 5, 8, 34, (52, 50, 54)), (33.5, 2.4, 11.5, 27.4, (138, 34, 30)), (72, 4.6, 8.4, 33.4, (108, 74, 40))):
        door(s, x, base, half, top, c)
    s.torch(13, 12, 20).torch(83, 12, 20).torch(39.4, 14.4, 7, (1.2, .7, .3)).torch(57.4, 14.4, 7, (1.2, .7, .3))
    return s


@scene
def jardin():
    s = sky(8, (0, (60, 100, 150)), (.6, (150, 176, 180)), (1, (236, 214, 160)), clouds=(214, 212, 204), cover=.55, floor=24)
    for i, (y, c) in enumerate(((20, (126, 150, 134)), (22, (92, 126, 92)), (25, (62, 100, 56)))):
        ridge = y + 3 * (noise(40 + i, 14, 9, y=Y * 0) - .5)
        s.put((Y > ridge).astype(np.float32)[..., None], A(c) * (.8 + .4 * noise(50 + i, 1.2, .6))[..., None])
    s.put((Y > 28).astype(np.float32)[..., None], A([74, 116, 48]) * (.6 + .7 * noise(9, .5, .9))[..., None] * (1.15 - (Y - 28) / 24)[..., None])
    s.put(lambda b: b.poly((46.6, 22), (48.4, 22), (66, 40), (28, 40)), A([196, 170, 122]) * (.8 + .4 * noise(4, 1, .5))[..., None], .15)
    chance = np.random.default_rng(6)
    for _ in range(30):
        x, y = chance.random() * 96, 22 + chance.random() ** 2 * 13
        if abs(x - 48) < (y - 20) * 1.1 + 1:
            continue
        k = (y - 19) * .32
        leaf = fbm(int(x * 9), k * .8, k * .6, n=3)
        s.put(lambda b: [b.box(x - k * .12, y - k, x + k * .12, y), b.oval(x + k, y, k * 1.4, k * .18)], (44, 38, 30), 0, .8)
        s.put(mask(lambda b: b.oval(x, y - k * 1.9, k * 1.1, k * 1.35), .12) * np.clip((leaf - .22) * 8, 0, 1)[..., None],
              ramp(leaf + (X - x) / k / 7 - (Y - y + 2 * k) / k / 8, (.25, (22, 50, 30)), (.6, (58, 100, 44)), (.95, (160, 176, 84))))
    for c in ((214, 62, 66), (240, 206, 84), (236, 232, 240), (150, 84, 190)):
        spots = [(chance.random() * 96, 31 + chance.random() * 9) for _ in range(70)]
        s.put(lambda b: [b.oval(x, y, .14 + (y - 30) * .035) for x, y in spots if abs(x - 48) > (y - 20) * 1.05 + 1], c)
    s.ambient = (.98, .97, .95)
    return s.dust(8, 18, (150, 140, 90), 7, .13)


@scene
def sala_de_infusiones():
    s = room((92, 100, 82), (86, 74, 56), seed=9)
    for x, y, k, turn in ((26, 31, 1.0, 1), (48, 27.5, .7, -1), (70, 32, 1.1, 1), (84, 28, .7, -1)):
        s.put(lambda b: b.oval(x, y + 4 * k, 9 * k, 1.2 * k), (20, 18, 14), .3, .7)
        s.put(lambda b: [b.line((x + d * k, y), (x + d * k + turn * k * 1.4, y + 4.4 * k), width=.7 * k) for d in (-6, 6, -3, 3)], (52, 34, 20))
        s.put(lambda b: b.poly((x - 8 * k, y - turn * k), (x + 7 * k, y - 1.6 * k), (x + 8.4 * k, y + turn * k), (x - 7 * k, y + 1.3 * k)), A([128, 84, 46]) * (.7 + .5 * noise(5, 5, .4))[..., None])
        for d, c in ((-4, (90, 170, 120)), (0, (196, 150, 70)), (3.4, (170, 90, 130))):
            s.put(lambda b: [b.oval(x + d * k, y - 1.9 * k, 1 * k, .9 * k), b.box(x + (d - .3) * k, y - 3.6 * k, x + (d + .3) * k, y - 2 * k)], c)

        def steam(t, x=x, y=y, k=k):
            up = np.clip((y - 3 * k - Y) / (11 * k), 0, 1)
            wave = np.sin(up * 9 - 2 * np.pi * t + x) * 1.3 * k * up
            return (np.exp(-((X - x - wave) / (.5 * k + 2.2 * k * up)) ** 2) * (Y < y - 3 * k) * (1 - up) * 60)[..., None] * A([.8, 1, .85])

        s.moving.append(steam)
    return s.torch(12, 11, 20).torch(84, 11, 20).light(48, 12, 14, (.7, .8, .5), .05)


@scene
def alcoba_de_la_doncella():
    s = room((104, 92, 98), (70, 56, 52), back=.62, seed=14, joint=.75)
    damp = np.clip((fbm(15, 9, 14) - .5) * 5, 0, 1)[..., None]
    s.base = s.base * (1 - damp * .55) + A([30, 44, 38]) * damp * .3
    s.put(lambda b: [b.box(20, 26, 50, 31), b.box(19, 18, 21, 34), b.box(49, 23, 51, 34)], (76, 46, 32))
    s.put(lambda b: [b.poly((21, 24), (49, 24), (50, 29), (20, 29))], A([176, 158, 162]) * (.75 + .4 * noise(3, 5, 1.2))[..., None], .2)
    s.put(lambda b: b.oval(25.5, 23.4, 4, 1.4), (214, 204, 198), .2)
    s.put(lambda b: [b.box(62, 12, 76, 33)], A([98, 62, 40]) * (.7 + .5 * noise(6, .6, 9))[..., None])            # the wardrobe
    s.put(lambda b: [b.box(68.8, 13, 69.2, 32.5), b.box(61.4, 11.2, 76.6, 12.4)], (44, 26, 18))
    s.put(lambda b: [b.oval(68, 23, .35), b.oval(70, 23, .35)], (220, 180, 90))
    s.put(lambda b: b.box(55, 27, 58.4, 33), (84, 54, 36)).put(lambda b: b.box(56.4, 24.6, 57, 27), (224, 214, 190))
    s.torch(56.7, 23.9, 19, (1.6, 1, .55))
    return s.dust(3, 14, (60, 70, 80), -9, .1)


@scene
def calabozos():
    s = room((70, 78, 82), (50, 56, 58), seed=21, joint=.4)
    wet = np.clip((fbm(22, 3, 15) - .52) * 6, 0, 1)[..., None]
    s.base = s.base * (1 - wet * .5) + A([26, 52, 40]) * wet * .5
    s.put(lambda b: b.box(28, 10, 68, 28), (8, 9, 12), .1, .94)
    if not gone:
        skeleton(s, 56, 18.4, 1.0, (120, 116, 100))
    s.put(lambda b: [b.box(x, 9, x + .9, 28.6) for x in np.arange(28, 68.5, 3.3)] + [b.box(27, y, 69, y + .8) for y in (9, 17, 28)], (74, 76, 84))
    s.put(lambda b: [b.line((10, 8), (10.6, 15), (9.8, 20), width=.5), b.line((86, 6), (85.4, 14), (86.4, 19), width=.5)], (84, 84, 90))
    s.put(lambda b: [b.oval(9.8, 21, 1.4, 1.2), b.oval(86.4, 20, 1.4, 1.2)], (84, 84, 90)).put(lambda b: [b.oval(9.8, 21, .9, .7), b.oval(86.4, 20, .9, .7)], (30, 34, 36))
    s.put(lambda b: b.oval(46, 35, 17, 2.4), (30, 44, 50), .2)
    s.torch(19, 13, 21, (1.5, .95, .5))

    def drops(t):
        def draw(b):
            for x, p in ((40, 0), (52, .4), (46, .7), (33, .2)):
                q = (t + p) % 1
                b.oval(x, 2 + 33 * q * q, .16, .5)
                b.oval(x, 35, 5 * ((q + .2) % 1), .7 * ((q + .2) % 1), int(90 * (1 - (q + .2) % 1)))
        return mask(draw, .05) * A([110, 150, 170])

    s.moving.append(drops)
    return s


@scene
def almacenes():
    s = room((84, 62, 58), (66, 40, 38), seed=27)
    s.put(lambda b: [b.box(0, 5.4, 96, 6.2)], (52, 50, 52))
    chance = np.random.default_rng(4)
    for x in (8, 19, 31, 42, 54, 66, 78, 89):
        y, k = 11 + chance.random() * 2, 1 + .25 * abs(x - 48) / 48
        s.put(lambda b: b.line((x, 5), (x, y - 1), (x + .8, y), width=.4), (120, 120, 124))
        shape = lambda b: [b.oval(x, y + 6 * k, 2.6 * k, 6 * k), b.oval(x + .4, y + 1.6 * k, 1.3 * k, 2.4 * k)]
        s.put(shape, ramp(noise(int(x), 1.1, 3), (.2, (96, 26, 28)), (.6, (164, 66, 58)), (1, (224, 176, 156))), .1)
        s.put(lambda b: [b.line((x - 1.6 * k, y + q * k), (x + 1.7 * k, y + (q + .5) * k), width=.25) for q in (4, 5.4, 6.8, 8.2)], (222, 190, 170), 0, .6)
    s.put(lambda b: [b.oval(30, 35.5, 14, 2), b.oval(70, 36, 11, 1.6)], (74, 10, 14), .4)
    s.put(lambda b: b.poly((36, 36), (40, 31), (56, 30.4), (63, 33), (61, 37), (42, 38)), A([132, 122, 112]) * (.6 + .6 * fbm(8, 5, 2))[..., None], .3)   # covered
    s.ambient = (.34, .28, .3)
    return s.torch(24.6, 13.4, 19).torch(72.6, 13.4, 19)


@scene
def sala_de_banos():
    s = Scene(ramp(Y / 24, (0, (30, 48, 58)), (1, (150, 176, 172))), ambient=(.9, .95, 1))
    s.put((Y > 23).astype(np.float32)[..., None], ramp((Y - 23) / 17, (0, (120, 172, 170)), (1, (22, 74, 88))), .4)
    for i in range(5):
        for side in (-1, 1):
            k = 1.0 / (1 + i * .75)
            x, base = 48 + side * 44 * k, 23 + 13 * k
            m = np.clip(1.1 - i * .2, 0, 1)
            s.put(lambda b: [b.box(x - 3.4 * k, 23 - 26 * k, x + 3.4 * k, base), b.box(x - 4.6 * k, base - 1.6 * k, x + 4.6 * k, base)],
                  (A([176, 186, 180]) * (.6 + .6 * np.exp(-((X - x + k) / (1.8 * k)) ** 2))[..., None]) * m + A([134, 164, 162]) * (1 - m), .05)
            s.put(lambda b: b.box(x - 3 * k, base, x + 3 * k, base + 9 * k), (140, 170, 170), .6, .28)
    s.put(lambda b: b.poly((0, 37), (18, 36), (16, 40), (0, 40)), (170, 168, 156))

    def water(image, t):
        d = np.clip((Y - 23) / 17, 0, 1)
        r = np.sin(Y * (9 - 6 * d) - 2 * np.pi * t + 3 * noise(3, 9, 2)) * noise(5, 7, .7, 0)
        fog = sum(k * fbm(6, 24, 7, q * 8) for k, q in ((1 - t, t), (t, t - 1)))
        cloud = np.clip(fog * 1.6 - .45, 0, 1) * np.exp(-((Y - 20) / 9) ** 2)
        image = image + (d * np.clip(r, 0, 1) * 46)[..., None] * A([.8, 1, 1])
        return image * (1 - .75 * cloud[..., None]) + A([190, 206, 202]) * .75 * cloud[..., None]

    s.after.append(water)
    return s


@scene
def cuarto_del_guerrero():
    s = room((104, 84, 70), (112, 74, 46), back=.55, seed=30, tiles=False)
    s.put(lambda b: b.poly((26, 34), (70, 34), (78, 39.6), (18, 39.6)), A([120, 30, 34]) * (.75 + .4 * noise(6, 2, 1))[..., None])
    s.put(lambda b: b.poly((28, 34.6), (68, 34.6), (74, 39), (22, 39)), (150, 112, 60), 0, .35)
    s.put(lambda b: [b.box(24, 24, 44, 30), b.box(23, 19, 24.4, 32), b.box(43.6, 22, 45, 32)], (70, 44, 28))
    s.put(lambda b: b.box(24.4, 22.8, 43.6, 26.6), A([148, 40, 40]) * (.8 + .3 * noise(2, 6, 2))[..., None], .15).put(lambda b: b.oval(27.6, 22.6, 2.8, 1), (218, 206, 184), .1)
    s.put(lambda b: [b.poly((55, 12), (63, 12), (63, 18), (59, 22), (55, 18))], (128, 36, 34)).put(lambda b: [b.box(58.5, 12, 59.5, 21), b.box(55, 15, 63, 16)], (206, 172, 92))
    s.put(lambda b: [b.box(54, 26, 66, 32), b.box(53.4, 25, 66.6, 26.6)], (96, 62, 36)).put(lambda b: [b.box(59.2, 27.4, 60.8, 29), b.box(56, 25, 56.6, 32), b.box(63.4, 25, 64, 32)], (196, 160, 84))
    s.put(lambda b: [b.box(34 + i * 3, 12.6, 34.5 + i * 3, 13.8) for i in range(5)], (60, 48, 44))        # hooks where no weapon hangs
    return s.torch(17, 12, 21).torch(79, 12, 21)


@scene
def sala_de_armas():
    s = room((88, 84, 92), (72, 58, 50), back=.5, seed=33)
    steel = A([176, 184, 200]) * (.55 + .7 * noise(9, .7, 5))[..., None]
    for i, x in enumerate(np.linspace(28, 68, 9)):
        s.put(lambda b: [b.poly((x - .55, 11), (x, 9.4), (x + .55, 11), (x + .5, 20), (x - .5, 20))], steel)
        s.put(lambda b: [b.box(x - 1.6, 20, x + 1.6, 20.7), b.box(x - .3, 20.6, x + .3, 23)], (170, 128, 60))
    for x, side in ((13, 1), (83, -1)):
        s.put(lambda b: b.oval(x, 17, 6, 7.4), (150, 40, 38)).put(lambda b: b.oval(x, 17, 4.6, 5.8), (196, 168, 92)).put(lambda b: b.oval(x, 17, 3.8, 4.9), (54, 58, 90)).put(lambda b: b.oval(x, 17, 1.3, 1.6), (220, 214, 200))
        s.put(lambda b: [b.line((x - 7, 28), (x + 7, 6), width=.5), b.line((x + 7, 28), (x - 7, 6), width=.5)], (108, 72, 42), 0, .9)
        s.put(lambda b: [b.poly((x + q * 7, 3), (x + q * 7.9, 6.6), (x + q * 6.1, 6.6)) for q in (-1, 1)], steel)
    for x in (38, 58):                          # suits of armour
        s.put(lambda b: [b.oval(x, 23.4, 1.5, 1.8), b.poly((x - 3, 25.4), (x + 3, 25.4), (x + 2, 31), (x - 2, 31)), b.box(x - 1.9, 31, x - .3, 37), b.box(x + .3, 31, x + 1.9, 37),
                         b.line((x - 3, 26), (x - 3.8, 32), width=1.1), b.line((x + 3, 26), (x + 3.8, 32), width=1.1)], steel)
        s.put(lambda b: b.box(x - 1.1, 23, x + 1.1, 23.4), (16, 14, 18))
    return s.torch(23.6, 12, 18).torch(72.4, 12, 18).light(48, 22, 14, (.7, .62, .55), .04)


@scene
def sala_de_lobos():
    s = sky(35, (0, (22, 28, 40)), (.7, (74, 84, 92)), (1, (140, 138, 124)), clouds=(64, 70, 80), floor=25)
    s.base = s.base + glow(70, 13, 9) * A([60, 62, 60])
    s.put((Y > 25 + 1.4 * (noise(3, 12, 5, y=Y * 0) - .5)).astype(np.float32)[..., None], A([50, 54, 42]) * (.55 + .9 * noise(4, 3, .5))[..., None])
    for x, y, a in ((20, 34, 11), (58, 31, 13), (82, 36, 10), (40, 28.4, 8)):
        s.put(lambda b: [b.oval(x, y, a, a * .11), b.oval(x + a * .5, y + .5, a * .6, a * .08)], (96, 106, 110), .15)
    s.put(lambda b: [b.line((14, 32), (14.6, 22), (13.4, 13), width=.9), b.line((14.4, 21), (20, 14), (21, 10), width=.45), b.line((14, 18), (8, 13), width=.4), b.line((18, 16.4), (23, 15), width=.3)], (18, 18, 20))
    chance = np.random.default_rng(2)
    for _ in range(90):
        x, y = chance.random() * 96, 28 + chance.random() * 12
        k = (y - 24) * .16
        s.put(lambda b: [b.line((x, y), (x + d * k, y - 1.6 * k), width=.12) for d in (-.5, 0, .4)], (92, 92, 58), 0, .8) if chance.random() < .4 else None
    wolves = () if gone else ((66, 25.6, .55, 1), (73, 26, .7, -1), (84, 25.4, .5, -1))
    for x, y, k, d in wolves:
        s.put(lambda b: [b.oval(x, y - 2.4 * k, 3 * k, 1.2 * k), b.poly((x + d * 2 * k, y - 3 * k), (x + d * 4 * k, y - 5 * k), (x + d * 5.6 * k, y - 3.8 * k), (x + d * 3.6 * k, y - 2 * k)),
                         b.poly((x + d * 3.6 * k, y - 4.6 * k), (x + d * 3.9 * k, y - 6 * k), (x + d * 4.4 * k, y - 4.7 * k)), b.line((x - d * 3 * k, y - 2.6 * k), (x - d * 5 * k, y - 1.2 * k), width=.6 * k)]
              + [b.box(x + q * k - .25 * k, y - 2 * k, x + q * k + .25 * k, y) for q in (-2.2, -1.5, 1.5, 2.2)], (14, 14, 18))

    def eyes(t):
        on = .35 + .65 * (np.sin(2 * np.pi * t) > -.8)
        return mask(lambda b: [b.oval(x + d * 4.3 * k, y - 4.2 * k, .24) for x, y, k, d in wolves], .08) * A([255, 210, 90]) * on

    def fog(image, t):
        f = sum(k * fbm(9, 22, 4, q * 10) for k, q in ((1 - t, t), (t, t - 1)))
        m = (np.clip(f * 1.7 - .55, 0, 1) * np.exp(-((Y - 27) / 5) ** 2) * .7)[..., None]
        return image * (1 - m) + A([128, 134, 132]) * m

    s.moving.append(eyes)
    s.after.append(fog)
    return s


@scene
def sala_de_la_bailarina():
    a, r = np.arctan2((Y - 19) * 1.5, X - 48), np.hypot(X - 48, (Y - 19) * 1.5)
    fold = np.abs(((a / (2 * np.pi) * 12) % 1) - .5) * 2
    cell = np.floor(r / 5 + fold * 1.4)
    glass = noise(5, 1, 1, x=cell * 3.7, y=fold * 2.4)
    line = np.exp(-((((r / 5 + fold * 1.4) % 1) - .02) / .035) ** 2) + np.exp(-(fold / .03) ** 2)
    s = Scene(np.zeros((h, w, 3), np.float32), ambient=(1, 1, 1))

    def colours(t):
        p = 2 * np.pi * (glass + t)
        c = np.stack([.5 + .5 * np.cos(p + q) for q in (0, 2.1, 4.2)], -1)
        return c * A([170, 130, 190]) * (.4 + .6 * np.exp(-r / 44))[..., None] + np.clip(line, 0, 1)[..., None] * 90 * np.exp(-r / 60)[..., None]

    def dancer(image, t):
        q = np.cos(2 * np.pi * t)
        m = mask(lambda b: [b.oval(48, 12.4, 1.1, 1.4), b.poly((47, 14), (49, 14), (48.6, 20), (47.4, 20)), b.poly((47.4, 19), (48.6, 19), (48 + 6 * (.6 + .4 * abs(q)), 23), (48 - 6 * (.6 + .4 * abs(q)), 23)),
                            b.line((47.7, 23), (48, 33), width=.7), b.line((48.4, 23), (48 + 3.4 * q, 27), (48, 29), width=.6), b.line((47.2, 14.8), (48 - 4 * q, 11), (48 - .6 * q, 7.4), width=.45), b.line((48.8, 14.8), (48 + 4 * q, 11), (48 + .6 * q, 7.4), width=.45)], .06)
        return image * (1 - m) + A([250, 236, 240]) * m + glow(48, 20, 9) * 46

    s.moving.append(colours)
    if not gone:
        s.after.append(dancer)
    return s


@scene
def boca_de_la_bestia():
    s = Scene(flesh(41), ambient=(.55, .5, .5))
    d = np.hypot((X - 48) / 40, (Y - 19) / 17)
    s.base = s.base * np.clip(d * 1.15, .03, 1.1)[..., None]
    s.put(lambda b: b.oval(48, 17, 11, 8), (12, 2, 6), 1.8)
    s.put(lambda b: b.poly((47, 7), (49, 7), (49.4, 13), (48, 15), (46.6, 13)), (170, 58, 60), .3)
    s.put(lambda b: [b.oval(48, 35, 24, 9), b.oval(48, 28, 15, 6)], ramp(fbm(3, 2.4, 1.6) + (X - 48) ** 2 / 900, (.2, (196, 92, 94)), (1, (132, 42, 50))), .6)
    s.put(lambda b: b.line((48, 24), (48, 40), width=.6), (110, 30, 40), .3)
    for i in range(12):
        x = 8 + i * 7.3
        k = 1 - abs(i - 5.5) / 13
        s.put(lambda b: b.poly((x - 3.2, -2), (x + 3.2, -2), (x + 2, 6 * k + 1), (x, 10.5 * k), (x - 2, 6 * k + 1)), ramp(Y / 11, (0, (150, 124, 84)), (1, (240, 230, 200))), .12)
        if abs(i - 5.5) > 1.6:
            s.put(lambda b: b.poly((x - 3.2, 42), (x + 3.2, 42), (x + 2, 35.4 - 2 * k), (x, 35.6 - 7 * k), (x - 2, 35.4 - 2 * k)), ramp((40 - Y) / 11, (0, (150, 124, 84)), (1, (236, 224, 192))), .12)
    s.light(48, 8, 40, (.75, .6, .55), .1)

    def breath(image, t):
        return image * (1 + .10 * np.sin(2 * np.pi * t)) + glow(48, 17, 9) * A([60, 8, 8]) * (1 + np.sin(2 * np.pi * t))

    s.after.append(breath)
    return s


def tunnel(seed, warm, deep, light, twist=.5, ribs=True):
    a, r = np.arctan2((Y - 18) * 1.35, X - 48), np.hypot(X - 48, (Y - 18) * 1.35) + .8
    z = 60 / r
    s = Scene(flesh(seed, warm, deep, 7) * np.clip(r / 34, .02, 1.2)[..., None], ambient=(.8, .75, .75))
    if ribs:
        ring = .5 + .5 * np.sin(np.log(r) * 9 + twist * np.sin(a * 3))
        s.base = s.base * (.35 + .9 * ring)[..., None]
    s.r, s.a, s.z = r, a, z
    return s


@scene
def interior_de_la_bestia():
    s = tunnel(51, (166, 50, 50), (40, 6, 20), None)
    for x, y, k in ((23, 20, 6), (72, 22, 5), (48, 31, 4)):
        s.put(lambda b: b.oval(x, y, k * 1.25, k), (196, 84, 80), .4).put(lambda b: b.oval(x, y, k * .85, k * .66), (18, 2, 8), .7)

    def beat(image, t):
        p = np.exp(-((t - .18) / .07) ** 2) + .7 * np.exp(-((t - .42) / .07) ** 2)
        wave = np.exp(-((np.log(s.r) - 1 - 4 * t) / .5) ** 2)[..., None]
        return image * (1 + .3 * p) + wave * A([70, 14, 14])

    s.after.append(beat)
    return s


@scene
def centro_del_corazon():
    s = Scene(flesh(61, (138, 24, 34), (34, 2, 12), 12) * .8, ambient=(.75, .7, .7))
    beatify = mask(lambda b: [b.oval(41, 17, 11, 10.5), b.oval(56, 16.4, 10, 9.6), b.poly((30.6, 20), (66, 19), (51, 36.4), (46, 36.6))], 1.2)
    body = ramp(fbm(62, 6, 6) - (Y - 14) / 60 + (50 - X) / 90, (.15, (70, 4, 16)), (.55, (176, 26, 34)), (.95, (244, 116, 96)))
    s.put(beatify, body)
    s.put(lambda b: [b.line((44, 9), (42, -2), width=4.4), b.line((53, 8), (56, -2), width=5), b.line((60, 11), (72, 3), (97, 4), width=3), b.line((34, 14), (20, 7), (-2, 9), width=3)], ramp(noise(2, 2, 2), (0, (120, 24, 40)), (1, (200, 74, 80))), .4)
    s.put(lambda b: [b.line((48, 9), (46, 18), (50, 26), (48, 34), width=.7), b.line((46.4, 18), (38, 22), (35, 27), width=.45), b.line((49.8, 25), (58, 24), (62, 19), width=.45), b.line((40, 21), (41, 28), width=.3), b.line((57, 24), (56, 29), width=.3)], (62, 30, 86), .1)

    def beat(image, t):
        p = np.exp(-((t - .18) / .06) ** 2) + .65 * np.exp(-((t - .4) / .06) ** 2)
        return image * (1 + .16 * p) + (glow(48, 20, 17) * .8 + beatify * .5) * A([110, 22, 18]) * p + glow(44, 12, 3) * 60

    s.after.append(beat)
    return still(s) if gone else s


@scene
def centro_de_los_pulmones():
    s = tunnel(71, (206, 128, 128), (84, 30, 44), None, 1.2)
    s.put(lambda b: b.oval(48, 14, 6, 4.4), (22, 6, 12), 1.5)
    chance = np.random.default_rng(7)
    s.put(lambda b: [b.oval(chance.random() * 96, chance.random() * 40, .8 + chance.random() * 2) for _ in range(150)], (236, 170, 166), .4, .35)

    def wind(t):
        out = np.zeros((h, w, 1), np.float32)
        for k in range(3):
            q = np.log(s.r) * 1.6 - (t + k / 3) * 3 % 3
            out += (np.exp(-(((q % 3) - 1.5) / .5) ** 2) * np.clip(noise(80 + k, .16, 9, x=s.a, y=s.a * 0) * 3 - 1.9, 0, 1))[..., None]
        return out * A([150, 160, 170])

    s.moving.append(wind)
    return still(s) if gone else s


@scene
def centro_del_estomago():
    s = Scene(flesh(81, (142, 92, 40), (40, 16, 10), 11) * np.clip(1.15 - Y / 60, .3, 1)[..., None], ambient=(.55, .55, .45))
    pool = mask(lambda b: b.poly((0, 27), (96, 26), (96, 40), (0, 40)), .4)
    s.put(pool, ramp((Y - 26) / 14, (0, (170, 176, 48)), (1, (64, 76, 18))))
    skeleton(s, 22, 22, 1.25)
    skeleton(s, 63, 20, 1.45)
    s.put(lambda b: [b.oval(45, 31, 2, 1.7)], (206, 198, 160)).put(lambda b: [b.oval(44.3, 31, .5), b.oval(45.8, 31, .5)], (30, 24, 10))
    s.put(pool * np.clip((Y - 31) / 3, 0, 1)[..., None], (118, 130, 34), 0, .85)
    s.light(48, 30, 34, (.9, .95, .4), .1)
    chance = np.random.default_rng(3)
    spots = chance.random((22, 4))

    def bubbles(t):
        def draw(b):
            for x, y, k, p in spots:
                q = (t + p) % 1
                b.oval(x * 96, 30 + y * 9, .3 + 1.3 * k * q, .2 + .8 * k * q, int(200 * (q < .92)))
                b.oval(x * 96, 30 + y * 9, max(.2 + 1.1 * k * q, .1), .15 + .65 * k * q, 40)
        return mask(draw, .05) * A([120, 130, 60])

    s.moving.append(bubbles)
    return still(s) if gone else s


@scene
def centro_del_cerebro():
    s = room((96, 70, 84), (60, 40, 56), (44, 28, 44), stone=False, back=.36)
    folds = np.abs(np.sin(fbm(91, 9, 8) * 24))
    s.base = s.base * (.5 + .6 * folds)[..., None]
    chance = np.random.default_rng(9)
    cards = {}
    for sx in (-1, 1):
        for i in range(11):
            z0, z1 = 1 / (1.02 - i * .058), 1 / (1.02 - (i + .86) * .058)
            for r in range(9):
                v0, v1 = -15 + r * 4, -15 + r * 4 + 3.2
                q = [(48 + sx * 47 / z, 17 + v / z) for z, v in ((z0, v0), (z1, v0), (z1, v1), (z0, v1))]
                cards.setdefault(int(chance.integers(4)), []).append((q, 1 / z0))
    for tone, quads in cards.items():
        s.put(lambda b: [b.poly(*q) for q, _ in quads], A([[156, 112, 70], [128, 88, 58], [176, 136, 88], [112, 74, 60]][tone]))
        s.put(lambda b: [b.oval(np.mean([p[0] for p in q]), np.mean([p[1] for p in q]), .3 * k + .06) for q, k in quads], (232, 196, 110))
    s.light(48, 16, 20, (1.5, 1.1, 1.5), .1).add(glow(48, 16, 7) * A([120, 80, 140]))

    def card(image, t):
        q = np.sin(np.pi * t) ** 2
        x, y, k = 72 - 24 * q, 20 - 5 * q, 1.4 + 2.2 * q
        paper = mask(lambda b: b.poly((x - 2 * k, y - 1.2 * k), (x + 2 * k, y - 1.5 * k), (x + 2.1 * k, y + 1.2 * k), (x - 1.9 * k, y + 1.4 * k)), .08)
        ink = mask(lambda b: [b.line((x - 1.5 * k, y + (j - 1) * .7 * k), (x + 1.4 * k, y + (j - 1) * .7 * k - .15 * k), width=.12 * k) for j in range(3)], .05)
        image = image + glow(x, y, 5 * k ** .5) * A([70, 60, 90])
        return image * (1 - paper) + A([246, 236, 206]) * paper * (1 - .7 * ink)

    s.after.append(card)
    return still(s) if gone else s


@scene
def salon_de_recepciones():
    s = room((92, 78, 84), (110, 84, 76), (40, 30, 40), back=.26, cy=15, tiles=True, brick=(9, 5), seed=44)
    for i in range(5):
        k = 1 / (1 + i * .62)
        for side in (-1, 1):
            x = 48 + side * 41 * k
            s.put(lambda b: [b.box(x - 3.2 * k, 15 - 30 * k, x + 3.2 * k, 15 + 21 * k), b.box(x - 4.4 * k, 15 + 18.6 * k, x + 4.4 * k, 15 + 21 * k)], A([112, 98, 104]) * (.4 + .9 * np.exp(-((X - x + side * k) / (1.6 * k)) ** 2))[..., None] * (.45 + .55 * k))
    s.put(lambda b: b.poly((45, 21), (51, 21), (62, 40), (34, 40)), A([120, 22, 34]) * (.8 + .3 * noise(3, 2, 1))[..., None])
    s.put(lambda b: b.arch(48, 7.4, 21, 3.6), (24, 12, 20))
    s.put(lambda b: b.box(47.75, 18.9, 48.05, 20.8), (190, 170, 150)).put(lambda b: b.oval(47.9, 18.6, .28), (214, 184, 160))      # a man, for size
    s.light(48, 14, 13, (1.3, .8, .6), .08).light(20, 6, 18, (.7, .5, .6)).light(76, 6, 18, (.7, .5, .6))
    eyes = [(12, 8), (30, 11.4), (85, 9), (66, 11), (41, 5)]

    def watch(t):
        def draw(b):
            for i, (x, y) in enumerate(eyes):
                f = int(255 * np.clip(np.sin(2 * np.pi * (t + i * .21)) * 2, 0, 1))
                b.oval(x, y, .32, .2, f)
                b.oval(x + 1.5, y, .32, .2, f)
        return mask(draw, .06) * A([255, 190, 80])

    s.moving.append(watch)
    return s


@scene
def alcoba_de_la_bruja():
    s = room((84, 74, 96), (62, 46, 44), seed=46)
    s.put(lambda b: b.arch(70, 7.6, 22.4, 5.4), (60, 48, 60)).put(lambda b: b.arch(70, 8.6, 21.6, 4.5), ramp(Y / 22, (.3, (26, 34, 78)), (1, (96, 110, 160))))
    s.put(lambda b: b.oval(71.4, 13, 2), (244, 238, 210)).put(lambda b: [b.box(69.8, 8, 70.2, 22), b.box(65, 15, 75, 15.5)], (50, 38, 46))
    s.put(lambda b: [b.box(20, 13.4, 40, 14.1), b.box(20, 19.4, 40, 20.1)], (74, 46, 34))
    chance = np.random.default_rng(4)
    for y in (13.4, 19.4):
        for x in np.arange(21.5, 39, 2.5):
            c = [(120, 190, 110), (190, 90, 150), (200, 170, 80), (90, 140, 190)][chance.integers(4)]
            s.put(lambda b: [b.oval(x, y - 1.1, .95, 1.1), b.box(x - .3, y - 3.2, x + .3, y - 1.6)], c)
    s.put(lambda b: [b.line((82, 34), (87, 12), width=.5), b.poly((79.6, 34), (83.8, 34.6), (83.6, 39), (77.4, 38))], (140, 98, 54))
    s.put(lambda b: b.oval(48, 38, 11, 1.8), (14, 10, 12), .4, .8)
    s.put(lambda b: [b.oval(48, 32, 9, 6), b.box(39.4, 27, 56.6, 28.6)], A([36, 34, 42]) * (.6 + 1.2 * np.exp(-((X - 44) / 3) ** 2))[..., None])
    s.put(lambda b: b.oval(48, 27.4, 8.4, 1.5), (110, 236, 100))
    s.light(48, 25, 18, (.5, 1.5, .5), .16).light(48, 38, 10, (1.6, .7, .2), .25).light(70, 14, 14, (.5, .6, 1.0), 0).add(glow(48, 26, 8) * A([20, 90, 24]))
    s.add(glow(46, 38.6, 3) * A([220, 100, 20])).add(glow(51, 38.8, 2.6) * A([220, 120, 30]))

    def smoke(t):
        up = np.clip((27 - Y) / 26, 0, 1)
        n = noise(5, 4, 5, 0, t * 320 % 320 * 0 + 5 * t)
        wave = np.sin(up * 8 - 2 * np.pi * t) * 3 * up
        return (np.exp(-((X - 48 - wave) / (4 + 5 * up)) ** 2) * (Y < 27) * (1 - up) * (.5 + .6 * n * 0 + .3) * 70)[..., None] * A([.45, 1, .5])

    s.moving.append(smoke)
    return s


@scene
def laboratorio_de_la_bestia():
    s = room((76, 90, 92), (56, 60, 62), seed=48)
    s.put(lambda b: [b.box(24, 12.6, 72, 13.3), b.box(24, 18.6, 72, 19.3)], (70, 52, 40))
    chance = np.random.default_rng(8)
    for y in (12.6, 18.6):
        for x in np.arange(26, 71, 3.1):
            c = A([(90, 170, 150), (180, 150, 80), (150, 90, 150), (90, 120, 180)][chance.integers(4)])
            s.put(lambda b: [b.oval(x, y - 1.2, 1.15, 1.2), b.box(x - .4, y - 3.7, x + .4, y - 1.6)], c * (.6 + .4 * chance.random()))
    s.put(lambda b: [b.poly((8, 31), (88, 31), (94, 34.6), (2, 34.6))], A([104, 76, 54]) * (.7 + .5 * noise(5, 6, .5))[..., None]).put(lambda b: b.box(2, 34.6, 94, 36), (58, 40, 30))
    jars = (17, 37.5, 58.5, 79)
    for i, x in enumerate(jars):
        s.put(lambda b: b.box(x - 5, 20.4, x + 5, 33), ramp((Y - 20) / 13, (0, (70, 150, 120)), (1, (120, 220, 160))) * (.55 + .5 * np.exp(-((X - x + 3) / 1.2) ** 2))[..., None])
        s.put(lambda b: [b.box(x - 5.4, 18.8, x + 5.4, 20.8), b.box(x - 5.4, 32.4, x + 5.4, 33.6)], (120, 110, 96))
        s.light(x, 27, 9, (.4, 1.1, .7), .08)

    def homunculi(image, t):
        for i, x in enumerate(jars):
            y = 26 + .7 * np.sin(2 * np.pi * (t + i / 4))
            q = .5 * np.sin(2 * np.pi * (t + i / 3))
            m = mask(lambda b: [b.oval(x, y - 2.2, 1.9, 1.8), b.oval(x + .2, y + 1.4, 1.3, 2), b.line((x - 1, y + .6), (x - 2.8, y + 1.6 + q), width=.6), b.line((x + 1.2, y + .6), (x + 2.8, y - .4 - q), width=.6),
                                b.line((x - .4, y + 3), (x - 1, y + 5.4), width=.7), b.line((x + .8, y + 3), (x + 1.4, y + 5.2), width=.7)], .1)
            e = mask(lambda b: [b.oval(x - .7, y - 2.2, .32, .4), b.oval(x + .7, y - 2.2, .32, .4)], .04)
            image = image * (1 - m) + A([226, 178, 150]) * m
            image = image * (1 - e) + A([20, 14, 20]) * e
        return image

    s.after.append(homunculi)
    return s


@scene
def cuarto_de_espejos():
    s = Scene(np.zeros((h, w, 3), np.float32) + A([16, 20, 30]), ambient=(1, 1, 1))
    for i in range(9):                         # a mirror within a mirror
        k = .8 ** i
        x, y = 48 + 5 * (1 - k), 19 - 1.5 * (1 - k)
        s.put(lambda b: b.box(x - 46 * k, y - 19 * k, x + 46 * k, y + 20 * k), A([146, 112, 60]) * (.5 + .5 * k), .03)
        s.put(lambda b: b.box(x - 43.6 * k, y - 17 * k, x + 43.6 * k, y + 18 * k), ramp((X + Y) / 130, (0, (50, 66, 88)), (.5, (96, 118, 140)), (1, (40, 52, 74))) * (.35 + .6 * k), .03)
    for i in range(7, -1, -1):                 # and you in every one of them
        k, side = .78 ** i, 1 if i % 2 else -1
        q, y = 48 + side * 21 * k ** .8, 19 + 2 * k
        coat = A([92, 60, 62]) * (.35 + .65 * k) + A([70, 92, 116]) * (1 - k) * .8
        s.put(lambda b: b.poly((q - 5 * k, y + 19 * k), (q - 4.4 * k, y - 1 * k), (q - 1.4 * k, y - 3.4 * k), (q + 1.4 * k, y - 3.4 * k), (q + 4.4 * k, y - 1 * k), (q + 5 * k, y + 19 * k)), coat, .05)
        s.put(lambda b: b.oval(q, y - 6.4 * k, 2.4 * k, 3 * k), A([206, 164, 138]) * (.35 + .65 * k) + A([70, 92, 116]) * (1 - k) * .6, .05)
        s.put(lambda b: b.poly((q - 2.6 * k, y - 6.6 * k), (q - 2.4 * k, y - 9.6 * k), (q + 2.4 * k, y - 9.6 * k), (q + 2.6 * k, y - 6.6 * k), (q, y - 8.4 * k)), coat * .5, .05)

    def gleam(t):
        q = (X + Y * .8) - (t * 190 - 30)
        return (np.exp(-(q / 5) ** 2) * 60 + np.exp(-((q - 9) / 1.6) ** 2) * 40)[..., None] * A([.9, 1, 1.1])

    s.moving.append(gleam)
    return s


@scene
def celda_pequena():
    s = room((82, 78, 76), (60, 54, 50), back=.7, seed=52, joint=.4)
    s.put(lambda b: b.box(30, 30, 52, 32), (80, 56, 38)).put(lambda b: [b.line((31, 24), (31, 31), width=.3), b.line((51, 24), (51, 31), width=.3)], (90, 90, 96))
    s.put(lambda b: b.poly((29, 29.4), (52, 29), (53, 30.8), (30, 31)), (148, 126, 80), .2)
    s.put(lambda b: [b.line((60 + i * 1.1 + (i // 5) * 1.6, 14), (60.2 + i * 1.1 + (i // 5) * 1.6, 17.4), width=.22) for i in range(14)] + [b.line((59.4 + j * 7.1, 17), (65 + j * 7.1, 14.6), width=.22) for j in range(2)], (176, 170, 160))
    s.ambient = (.24, .25, .3)
    beam = mask(lambda b: b.poly((44, -1), (52, -1), (66, 40), (34, 40)), 2)
    s.light(48, 33, 15, (.9, .95, 1.1), .03).add(beam * A([20, 24, 32]))
    return s.dust(4, 40, (110, 120, 140), -6, .1)


def maze(s):
    for x in (18, 48, 78):
        k = 1 if x != 48 else .72
        door(s, x, 27 + 4 * k, 5 * k, 14 - 1.5 * k + 2, (92, 84, 78), frame=(52, 48, 54))
    return s


@scene
def laberinto():
    s = room((82, 80, 92), (62, 56, 58), (58, 54, 66), back=.5, cy=22, seed=54, brick=(4, 2))
    s.put((Y < 10.5).astype(np.float32)[..., None], A([50, 47, 58]) * (.6 + .8 * noise(4, 5, 1.4))[..., None], 0, .9)
    s.put(lambda b: b.box(0, 9.8, 96, 11), (14, 12, 18), .5)
    maze(s).ambient = (.26, .25, .34)
    return s.light(48, 32, 24, (1.2, .85, .5), .2).light(48, 12, 16, (.4, .3, .25), .2)


@scene
def sala_del_columna():
    s = room((116, 78, 66), (104, 54, 46), seed=57, stone=False)
    s.base = s.base * (.86 + .2 * (np.sin(X * 2.4) > .2) * (Y < 28))[..., None]
    s.put(lambda b: b.poly((22, 33), (74, 33), (84, 39.8), (12, 39.8)), A([126, 32, 42]) * (.7 + .5 * noise(6, 1.6, .7))[..., None])
    s.put(lambda b: [b.box(37, 14, 59, 29), b.box(35.6, 12.6, 60.4, 14.4)], (124, 116, 112)).put(lambda b: b.arch(48, 17, 29, 6.4), (16, 8, 8))
    s.put(lambda b: [b.oval(15, 26, 7, 8), b.box(9, 27, 24, 34), b.oval(24.6, 29, 1.8, 3.6)], A([110, 46, 38]) * (.7 + .5 * noise(7, 3, 3))[..., None], .3)
    s.put(lambda b: [b.oval(81, 26, 7, 8), b.box(72, 27, 87, 34), b.oval(71.4, 29, 1.8, 3.6)], A([110, 46, 38]) * (.7 + .5 * noise(8, 3, 3))[..., None], .3)
    s.light(48, 26, 24, (1.7, .9, .4), .2)

    def fire(t):
        n = sum(k * noise(3, 1.4, 2.2, 0, q * 12) for k, q in ((1 - t, t), (t, t - 1)))
        up = np.clip((28.6 - Y) / 9, 0, 1)
        f = np.clip(n * 1.7 - up * 1.3 - np.abs(X - 48) / 14, 0, 1) * (Y < 28.8) * (Y > 18) * (np.abs(X - 48) < 6.2)
        return f[..., None] * A([330, 170, 50])

    def shade(image, t):                      # something evil in the air
        m = np.clip(sum(k * fbm(13, 13, 8, q * 7) for k, q in ((1 - t, t), (t, t - 1))) * 2.4 - 1.05, 0, 1) * np.clip(1 - Y / 20, 0, 1)
        return image * (1 - .85 * m[..., None])

    s.moving.append(fire)
    s.after.append(shade)
    return s


@scene
def sala_del_minotauro():
    rock = fbm(63, 8, 6)
    s = Scene(ramp(rock, (.2, (44, 32, 30)), (.6, (104, 78, 64)), (1, (156, 124, 100))) * np.clip(np.hypot((X - 48) / 44, (Y - 20) / 20), .25, 1.1)[..., None], ambient=(.3, .27, .3))
    s.put(lambda b: b.poly((0, 33), (30, 30), (66, 30), (96, 33), (96, 40), (0, 40)), A([92, 68, 52]) * (.5 + .8 * noise(3, 2.6, .8))[..., None], .3)
    s.put(lambda b: b.oval(48, 21, 13, 11), (12, 7, 9), 1.6)
    if not gone:
        s.put(lambda b: [b.oval(48, 15.4, 3.1, 3.3), b.poly((44, 13), (40, 9), (39.4, 5.6), (42, 9), (46, 12)), b.poly((52, 13), (56, 9), (56.6, 5.6), (54, 9), (50, 12)), b.oval(48, 17.8, 2, 1.8),
                         b.poly((40, 21), (45, 18.4), (51, 18.4), (56, 21), (54.4, 31), (41.6, 31)), b.line((40.8, 21.6), (38, 27), (40, 31), width=2.4), b.line((55.2, 21.6), (58, 27), (56, 31), width=2.4)], (30, 18, 16), .15)
        s.put(lambda b: [b.line((60, 34), (56.4, 17), width=.5), b.poly((53, 16), (57, 14), (60, 16.6), (57, 20.4), (54, 19))], (128, 128, 136))
    for x, y in ((8, 14), (20, 10), (32, 8), (48, 5), (64, 8), (76, 10), (88, 14)):
        s.torch(x, y, 11, (1.5, .85, .35))
    if gone:
        return s
    s.add(glow(46.8, 15.2, .5) * A([255, 60, 20])).add(glow(49.2, 15.2, .5) * A([255, 60, 20]))

    def breath(t):
        q = np.sin(np.pi * t)
        return (np.exp(-(((X - 48) / (3 + 4 * q)) ** 2 + ((Y - 20) / 2) ** 2)) * q * (1 - t) * 60 * noise(6, 2, 1.4))[..., None] * A([1, .95, .9])

    s.moving.append(breath)
    return s


@scene
def sala_del_enigma():
    s = room((110, 96, 70), (96, 80, 62), (52, 44, 40), back=.4, tiles=True, seed=66)
    door(s, 48, 26, 6, 9, (150, 116, 52), bar=(230, 190, 90), frame=(168, 140, 78))
    s.put(lambda b: [b.oval(48, 17, 2.4, 1.3)], (250, 236, 190)).put(lambda b: b.oval(48, 17, 1), (90, 20, 30))
    for x, k in ((14, 1.35), (28, .95), (68, .95), (82, 1.35)):
        y = 30 if k < 1 else 34
        s.put(lambda b: [b.box(x - 3 * k, y - 3 * k, x + 3 * k, y), b.oval(x, y - 14.6 * k, 1.4 * k, 1.7 * k), b.poly((x - 2.4 * k, y - 12 * k), (x + 2.4 * k, y - 12 * k), (x + 2 * k, y - 3 * k), (x - 2 * k, y - 3 * k)), b.box(x - .9 * k, y - 13.6 * k, x + .9 * k, y - 11.8 * k)],
              A([168, 158, 138]) * (.5 + .7 * np.exp(-((X - x + 1 * k) / (1.5 * k)) ** 2))[..., None])
    s.light(48, 16, 17, (1.4, 1.1, .6), .05).light(48, 36, 20, (.5, .4, .3), .05)
    rays = .5 + .5 * np.sin(np.arctan2(Y - 17, X - 48) * 14)
    r = np.hypot(X - 48, Y - 17)

    def shine(t):
        return ((.5 + .5 * np.sin(2 * np.pi * t)) * rays * np.exp(-r / 13) * 60 + np.exp(-r / 7) * 40)[..., None] * A([1, .85, .5])

    s.moving.append(shine)
    return s.dust(9, 26, (170, 140, 70), 5, .1)


@scene
def sala_de_juegos():
    s = room((70, 90, 74), (90, 64, 48), seed=68, tiles=True, back=.42)
    for r, (y, k) in enumerate(((25.5, .62), (30, .95), (36, 1.4))):
        for i in range(4):
            x = 48 + (i - 1.5) * 21 * k * 1.05
            s.put(lambda b: b.oval(x, y + 3.6 * k, 7 * k, 1.1 * k), (16, 12, 10), .3, .7).put(lambda b: b.box(x - .8 * k, y, x + .8 * k, y + 3.4 * k), (64, 40, 24))
            s.put(lambda b: b.oval(x, y + .5 * k, 7 * k, 1.9 * k), (70, 42, 24)).put(lambda b: b.oval(x, y, 7 * k, 1.8 * k), A([36, 104, 62]) * (.8 + .3 * noise(3, .6, .4))[..., None])
            spots = [(x + np.cos(q / 12 * 6.283) * 5 * k * (1 if q % 2 else .52), y - .35 * k + np.sin(q / 12 * 6.283) * 1.15 * k * (1 if q % 2 else .5)) for q in range(12)]
            s.put(lambda b: [b.line((p, z), (p + np.cos(a) * 1.05 * k, z - np.sin(a) * .95 * k), width=.12 * k) for p, z in spots for a in np.linspace(.1, 3.04, 9)], (46, 34, 28))
            s.put(lambda b: [b.oval(p, z - .1 * k, .72 * k, .5 * k) for p, z in spots], (96, 74, 56)).put(lambda b: [b.oval(p + .7 * k, z + .05 * k, .26 * k, .2 * k) for p, z in spots], (190, 160, 130))
    return s.torch(17, 10, 20).torch(79, 10, 20).light(48, 10, 20, (1.2, .95, .5), .06)


@scene
def sala_de_la_arana():
    s = Scene(ramp(Y / 40 + .25 * fbm(71, 14, 9), (0, (12, 14, 26)), (.6, (34, 36, 56)), (1, (8, 8, 14))), ambient=(.6, .62, .75))
    s.put(lambda b: b.poly((45.6, 16), (50.4, 16), (70, 41), (26, 41)), A([176, 174, 184]) * (.62 + .4 * fbm(72, 3, 1.6))[..., None] * np.clip((Y - 9) / 26, .3, 1)[..., None])
    s.put(lambda b: [b.line((45.6, 13.6), (24, 34), width=.6), b.line((50.4, 13.6), (72, 34), width=.6)] + [b.line((45.6 - 21.6 * q, 13.6 + 20.4 * q), (45.6 - 19.6 * q, 16 + 25 * q), width=.2 + .8 * q) for q in np.linspace(0, 1, 9) ** 1.7]
          + [b.line((50.4 + 21.6 * q, 13.6 + 20.4 * q), (50.4 + 19.6 * q, 16 + 25 * q), width=.2 + .8 * q) for q in np.linspace(0, 1, 9) ** 1.7], (150, 148, 160))
    web = [(48 + np.cos(a) * 52, 12 + np.sin(a) * 26) for a in np.linspace(0, 2 * np.pi, 17)[:-1]]
    s.put(lambda b: [b.line((48, 12), p, width=.12) for p in web] + [b.line(*[(48 + (x - 48) * q, 12 + (y - 12) * q + .6 * q) for x, y in (*web, web[0])], width=.1) for q in (.12, .24, .38, .54, .72, .92)], (196, 204, 226), 0, .55)
    s.light(48, 14, 22, (.8, .85, 1.1), .04)

    def spider(image, t):
        y = 9.6 + 1.0 * np.sin(2 * np.pi * t)
        legs = lambda b: [b.line((48, y), (48 + d * (5 + i), y - 5 + i * 1.6), (48 + d * (8.4 + i * .6), y + .6 + i * 2.2 + .5 * np.sin(2 * np.pi * (t + i / 4))), width=.5) for d in (-1, 1) for i in range(4)]
        m = mask(lambda b: [*legs(b), b.oval(48, y - 2, 4, 3.3), b.oval(48, y + 1.6, 2.1, 1.8), b.line((48, -1), (48, y), width=.12)], .06)
        e = mask(lambda b: [b.oval(48 + d, y + 1.9 + q, .24) for d, q in ((-.9, 0), (.9, 0), (-.35, .4), (.35, .4))], .05)
        return image * (1 - m) + A([16, 12, 18]) * m + e * A([255, 50, 40])

    if not gone:
        s.after.append(spider)
    return s


FRAMES = 12
SIZE = (864, 360)


def paint(name: str, folder: Path) -> None:
    """Paint a scene, and again without who lived there."""
    global gone
    for gone in (False, True)[: 1 + (name in DWELLERS)]:
        made = SCENES[name]()
        count = FRAMES if made.moving or made.after or made.lights else 1
        frames = [made.frame(i / count).resize(SIZE, Image.LANCZOS) for i in range(count)]
        path = folder / f"{name}{'_vacia' if gone else ''}.webp"
        frames[0].save(path, save_all=True, append_images=frames[1:], duration=160, loop=0, quality=72, method=4)
        print(path.name, path.stat().st_size // 1024, "KB", flush=True)


if __name__ == "__main__":
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    for scene_name in sys.argv[2:] or SCENES:
        paint(scene_name, target)
