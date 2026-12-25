"""Painting by code: surfaces, light and a few brushes.

A scene is an albedo (what colour things are), some lights that may flicker and
what shines by itself.  Units are those of a sheet of 96 by 40.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, K = 96, 40, 10
w, h = W * K, H * K
Y, X = np.mgrid[0:h, 0:w].astype(np.float32) / K
Color = tuple[float, float, float]


def noise(seed: int, sx: float, sy: float, dx: float = 0, dy: float = 0, x=X, y=Y):
    g = np.random.default_rng(seed).random((64, 64), dtype=np.float32)
    v, u = (y + dy) / sy, (x + dx) / sx
    v0, u0 = np.floor(v).astype(int), np.floor(u).astype(int)
    fv, fu = v - v0, u - u0
    fv, fu = fv * fv * (3 - 2 * fv), fu * fu * (3 - 2 * fu)
    at = lambda a, b: g[a % 64, b % 64]
    return ((at(v0, u0) * (1 - fu) + at(v0, u0 + 1) * fu) * (1 - fv)
            + (at(v0 + 1, u0) * (1 - fu) + at(v0 + 1, u0 + 1) * fu) * fv)


def fbm(seed: int, sx: float, sy: float, dx: float = 0, dy: float = 0, n: int = 4, x=X, y=Y):
    total = sum(noise(seed + i, sx / 2**i, sy / 2**i, dx * (1 + .4 * i), dy, x, y) * .5 ** (i + 1)
                for i in range(n))
    return total / (1 - .5**n)


def ramp(value, *stops: tuple[float, Color]):
    value = np.clip(value, 0, 1)
    at = [s[0] for s in stops]
    return np.stack([np.interp(value, at, [s[1][i] for s in stops]) for i in range(3)], -1)


def mask(draw: Callable[[Brush], object], blur: float = 0):
    sheet = Image.new("L", (w, h))
    draw(Brush(ImageDraw.Draw(sheet)))
    sheet = sheet.filter(ImageFilter.GaussianBlur(max(blur * K, .7)))
    return np.asarray(sheet, np.float32)[..., None] / 255


@dataclass
class Brush:
    d: ImageDraw.ImageDraw

    def poly(self, *points, f=255):
        self.d.polygon([(x * K, y * K) for x, y in points], fill=f)

    def box(self, x0, y0, x1, y1, f=255):
        self.d.rectangle([x0 * K, y0 * K, x1 * K, y1 * K], fill=f)

    def oval(self, x, y, rx, ry=None, f=255):
        ry = ry or rx
        self.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=f)

    def line(self, *points, width=.4, f=255):
        self.d.line([(x * K, y * K) for x, y in points], fill=f, width=max(1, int(width * K)),
                    joint="curve")

    def arch(self, x, top, base, half, f=255):
        self.oval(x, top + half, half, half, f)
        self.box(x - half, top + half, x + half, base, f)


def glow(x, y, size, squash=1.0):
    return np.exp(-((X - x) ** 2 + ((Y - y) * squash) ** 2) / size**2)[..., None]


@dataclass
class Scene:
    """What there is; :meth:`frame` lights it at a moment from 0 to 1."""

    base: np.ndarray
    ambient: Color = (.35, .33, .4)
    lights: list[tuple] = field(default_factory=list)  # x, y, size, colour, flicker
    shine: np.ndarray | float = 0.0
    moving: list[Callable[[float], np.ndarray]] = field(default_factory=list)
    after: list[Callable[[np.ndarray, float], np.ndarray]] = field(default_factory=list)

    front: np.ndarray | None = None  # what has been put: the sky moves behind

    def put(self, shape, colour, blur: float = 0, strength: float = 1):
        m = mask(shape, blur) if callable(shape) else shape
        self.front = m if self.front is None else np.maximum(self.front, m)
        self.base = self.base * (1 - m * strength) + np.asarray(colour, np.float32) * m * strength
        return self

    def light(self, x, y, size, colour, flicker=.12):
        self.lights.append((x, y, size, colour, flicker))
        return self

    def add(self, amount):
        self.shine = self.shine + amount
        return self

    def torch(self, x, y, size=17, colour=(1.9, 1.05, .45)):
        self.put(lambda b: b.poly((x - .5, y + .6), (x + .5, y + .6), (x + .2, y + 4), (x - .2, y + 4)),
                 (60, 40, 28))
        self.light(x, y, size, colour, .16)
        phase = x * 1.7

        def flame(t):
            lean = .35 * np.sin(2 * np.pi * (2 * t) + phase)
            tall = 1.9 + .5 * np.sin(2 * np.pi * 3 * t + phase)
            up = np.clip((y + .7 - Y) / tall, 0, 1)
            wide = .75 * (1 - up) ** .7 + .02
            f = np.exp(-(((X - x - lean * up) / wide) ** 2) * 1.6) * (Y < y + .7) * (up < 1)
            return f[..., None] * np.array([255, 200, 90]) + glow(x, y, 3.2) * np.array([120, 60, 18])

        self.moving.append(flame)
        return self

    def dust(self, seed, n, colour, rise=6.0, size=.16):
        chance = np.random.default_rng(seed)
        spots = chance.random((n, 3)) * [W, H, 1]

        def motes(t):
            def draw(b):
                for x, y, p in spots:
                    b.oval(x + np.sin(2 * np.pi * (t + p)) * .8, (y - rise * ((t + p) % 1)) % H, size,
                           f=int(255 * np.sin(np.pi * ((t + p) % 1))))
            return mask(draw, .06) * np.array(colour)

        self.moving.append(motes)
        return self

    def frame(self, t: float) -> Image.Image:
        lit = np.zeros((h, w, 3), np.float32) + np.array(self.ambient, np.float32)
        for x, y, size, colour, flicker in self.lights:
            beat = 1 + flicker * (.6 * np.sin(2 * np.pi * (3 * t) + x) + .4 * np.sin(2 * np.pi * (5 * t) + y))
            lit = lit + glow(x, y, size) * np.array(colour, np.float32) * beat
        out = self.base * lit + self.shine
        for move in self.moving:
            out = out + move(t)
        for change in self.after:
            out = change(out, t)
        edge = 1 - .42 * np.clip((((X - 48) / 58) ** 2 + ((Y - 20) / 27) ** 2) - .25, 0, 1)
        out = np.clip(out * edge[..., None], 0, None)
        out = 255 * (1 - np.exp(-out / 150)) / (1 - np.exp(-255 / 150))  # soft highlights
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def room(wall: Color, floor: Color | None = None, ceiling: Color | None = None, *, back=.5, cx=48.0,
         cy=17.0, stone=True, seed=1, brick=(5.0, 2.4), tiles=False, joint=.55) -> Scene:
    """A room seen from its middle; *back* is how near the far wall is."""
    floor = floor or tuple(c * .75 for c in wall)
    ceiling = ceiling or tuple(c * .5 for c in wall)
    side = np.where(X < cx, (cx - X) / cx, (X - cx) / (W - cx))
    down, up = (Y - cy) / (H - cy), (cy - Y) / cy
    s = np.maximum(np.maximum(side, np.maximum(down, up)), back)
    far = s <= back
    on_floor, on_top = ~far & (down >= s - 1e-4), ~far & (up >= s - 1e-4)
    z = 1 / s
    u = np.where(far, (X - cx) / back, np.where(on_floor | on_top, (X - cx) / s, z * 60 * np.sign(X - cx)))
    v = np.where(far, (Y - cy) / back, np.where(on_floor | on_top, z * 34, (Y - cy) / s))
    colour = np.where(on_floor[..., None], floor, np.where(on_top[..., None], ceiling, wall)).astype(np.float32)
    bw, bh = brick
    if tiles:
        flags = (np.floor(u / 8) + np.floor(v / 7)) % 2
        colour = np.where(on_floor[..., None], colour * (.62 + .55 * flags[..., None]), colour)
    row = np.floor(v / bh)
    cu, cv = (u / bw + .5 * (row % 2)) % 1, (v / bh) % 1
    tone = np.random.default_rng(seed).random((97, 89))
    each = tone[(row.astype(int)) % 97, np.floor(u / bw + .5 * (row % 2)).astype(int) % 89]
    grain = fbm(seed + 3, 3, 2, x=u, y=v)
    shade = .72 + .5 * grain
    if stone:
        line = (np.minimum(cu, 1 - cu) * bw < .16) | (np.minimum(cv, 1 - cv) * bh < .16)
        shade = shade * (.8 + .4 * each) * np.where(line, joint, 1)
    shade = shade * (.45 + .6 * np.clip(s, 0, 1)) * np.where(far, 1.12, 1)
    crease = np.minimum(np.abs(np.maximum(down, up) - side), 1) * s
    shade = shade * (.72 + .28 * np.clip(crease * 14, 0, 1)) if not stone else shade
    return Scene(colour * shade[..., None])


def sky(seed, *stops, clouds: Color | None = None, cover=.5, floor=33.0, speed=6.0) -> Scene:
    scene = Scene(ramp(Y / floor, *stops), ambient=(1, 1, 1))
    if clouds:
        def drift(image, t):
            c = sum(k * fbm(seed, 26, 8, d * speed) for k, d in ((1 - t, t), (t, t - 1)))
            m = np.clip((c - cover) * 4.5, 0, 1) * np.clip(1.2 - Y / floor, 0, 1)
            m = m * (1 - scene.front[..., 0]) if scene.front is not None else m
            return image * (1 - m[..., None] * .8) + np.array(clouds) * (m * (.7 + .6 * c))[..., None] * .8
        scene.after.append(drift)
    return scene
