"""
render.py - puppet nodes, multiplane camera, contact shadows, rostrum-camera finishing pass.
"""
import math
import numpy as np
from PIL import Image, ImageFilter

W, H = 1280, 720
LAYER_K = {0: .55, 1: .80, 2: .94, 3: 1.0, 4: 1.28, 5: 1.0}   # multiplane depth exponents
LAYER_BLUR = {0: .0, 1: .55, 2: .25, 3: 0.0, 4: 1.5, 5: 0.0}   # shallow depth of field
SHADOW_RGB = (22, 20, 34)


def T(x, y):
    return np.array([[1, 0, x], [0, 1, y], [0, 0, 1]], float)


def R(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def S(sx, sy=None):
    sy = sx if sy is None else sy
    return np.array([[sx, 0, 0], [0, sy, 0], [0, 0, 1]], float)


class Group:
    def __init__(self, lift=0.0):
        self.lift = lift


class Node:
    _n = 0

    def __init__(self, name, sprites, layer=3, z=0.0, parent=None, pos=(0, 0), rot=0.0, scl=(1, 1), lift=1.5,
                 alpha=1.0, jitter=.6, group=None, shadow=True):
        Node._n += 1
        self.id = Node._n
        self.name = name
        self.sprites = sprites if isinstance(sprites, (list, tuple)) else [sprites]
        self.layer, self.z, self.parent = layer, z, parent
        self.pos, self.rot, self.scl = tuple(pos), rot, tuple(scl) if not isinstance(scl, (int, float)) else (scl, scl)
        self.lift, self.alpha, self.jitter = lift, alpha, jitter
        self.group = group or (parent.group if parent is not None else None)
        self.vi = 0
        self.vis = True
        self.shadow = shadow

    def local(self):
        return T(*self.pos) @ R(self.rot) @ S(*self.scl)

    def world(self, memo):
        m = memo.get(self.id)
        if m is None:
            m = self.local() if self.parent is None else self.parent.world(memo) @ self.local()
            memo[self.id] = m
        return m

    def layer_eff(self):
        return self.layer

    def eff_lift(self):
        return self.lift + (self.group.lift if self.group else 0.0)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def ease_out(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def ease_in(t):
    t = min(1.0, max(0.0, t))
    return t ** 3


def lerp(a, b, t):
    return a + (b - a) * t


def seg(t, a, b):
    return min(1.0, max(0.0, (t - a) / (b - a)))


class Camera:
    def __init__(self, keys):
        self.keys = keys    # list of (t, cx, cy, c)

    def at(self, t):
        ks = self.keys
        if t <= ks[0][0]:
            return ks[0][1:]
        for (t0, *a), (t1, *b) in zip(ks[:-1], ks[1:]):
            if t0 <= t <= t1:
                u = ease((t - t0) / (t1 - t0))
                return tuple(lerp(x, y, u) for x, y in zip(a, b))
        return ks[-1][1:]


def layer_matrix(layer, cam, flat):
    cx, cy, c = cam
    k = LAYER_K[layer]
    k = k + (1 - k) * flat
    s = c ** k
    return np.array([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s], [0, 0, 1]], float), s


def _hash_rng(i, pose):
    return np.random.default_rng((i * 7919 + pose * 104729) & 0xFFFFFFFF)


def draw_node(canvas, node, Mw, sL, pose, flick, flat):
    sp = node.sprites[node.vi]
    r = _hash_rng(node.id, pose)
    ja = node.jitter * (1 - .35 * flat)
    jx, jy, jr = r.normal(0, ja * .55), r.normal(0, ja * .55), r.normal(0, .10 * ja)
    M = Mw @ R(jr)
    M[0, 2] += jx * sL
    M[1, 2] += jy * sL
    Ssp = M @ T(-sp.ox / sp.ss, -sp.oy / sp.ss) @ S(1 / sp.ss)
    cw, ch = sp.w, sp.h
    corners = np.array([[0, 0, 1], [cw, 0, 1], [cw, ch, 1], [0, ch, 1]], float) @ Ssp.T
    blur = LAYER_BLUR[node.layer]
    pad = int(2 * blur) + 1
    x0 = int(math.floor(corners[:, 0].min())) - pad
    y0 = int(math.floor(corners[:, 1].min())) - pad
    x1 = int(math.ceil(corners[:, 0].max())) + pad
    y1 = int(math.ceil(corners[:, 1].max())) + pad
    lift = max(0.0, node.eff_lift()) * (1 - .55 * flat)
    marg = int(8 + lift * sL * 2.2)
    if x1 < -marg or y1 < -marg or x0 > W + marg or y0 > H + marg:
        return
    bw, bh = x1 - x0, y1 - y0
    if bw <= 0 or bh <= 0 or bw * bh > 12_000_000:
        return
    inv = np.linalg.inv(Ssp)
    coeffs = (inv[0, 0], inv[0, 1], inv[0, 0] * x0 + inv[0, 1] * y0 + inv[0, 2],
              inv[1, 0], inv[1, 1], inv[1, 0] * x0 + inv[1, 1] * y0 + inv[1, 2])
    tile = sp.img.transform((bw, bh), Image.AFFINE, coeffs, Image.BICUBIC)
    if blur > 0.3:
        tile = tile.filter(ImageFilter.GaussianBlur(blur * (0.6 + .4 * (1 - flat))))
    a = tile.getchannel('A')
    al = node.alpha * sp.alpha
    if al < 0.999:
        a = a.point(lambda v: int(v * al))
    if node.shadow and lift >= 0:
        sig = (0.65 + .5 * lift) * sL
        dx = (0.45 + .42 * lift) * sL + r.normal(0, .25)
        dy = (0.75 + .66 * lift) * sL + r.normal(0, .25)
        op = (0.60 - .010 * lift) * flick * (1 + r.normal(0, .06)) * min(1.0, .35 + al)
        op = max(.18, min(.7, op))
        m = int(3 * sig + abs(dx) + abs(dy) + 3)
        pad_img = Image.new('L', (bw + 2 * m, bh + 2 * m), 0)
        pad_img.paste(a, (m, m))
        pad_img = pad_img.filter(ImageFilter.GaussianBlur(max(.5, sig)))
        pad_img = pad_img.point(lambda v: int(v * op))
        bx, by = x0 - m + int(round(dx)), y0 - m + int(round(dy))
        canvas.paste(SHADOW_RGB, (bx, by, bx + pad_img.width, by + pad_img.height), pad_img)
    canvas.paste(tile.convert('RGB'), (x0, y0), a)


def render_pose(nodes, cam, flat, pose, flick=1.0):
    canvas = Image.new('RGB', (W, H), (110, 92, 72))
    memo = {}
    mats = {}
    order = sorted((n for n in nodes if n.vis), key=lambda n: (n.layer, n.z, n.id))
    for n in order:
        if n.layer not in mats:
            mats[n.layer] = layer_matrix(n.layer, cam, flat)
        LM, sL = mats[n.layer]
        Mw = LM @ n.world(memo)
        # scale of the node's own world matrix is folded into Mw already; sL used for shadow distances
        draw_node(canvas, n, Mw, sL, pose, flick, flat)
    return canvas


# ------------------------------------------------------------------ rostrum camera pass
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)


def _lamp():
    # lamp falloff: hot spot up-left of centre, dim corners, slightly warm centre / cool edge
    cx, cy = W * .46, H * .40
    d = np.sqrt(((_xx - cx) / (W * .62)) ** 2 + ((_yy - cy) / (H * .78)) ** 2)
    f = 1.06 - .50 * np.clip(d, 0, 1.6) ** 2.1
    return f[..., None]


_LAMP = _lamp()
_WARM = np.array([1.03, 1.0, .95], np.float32)[None, None, :]
_COOL = np.array([.95, .99, 1.06], np.float32)[None, None, :]


def finish(img, frame, rng_seed=0):
    r = np.random.default_rng(rng_seed * 100003 + frame * 7 + 1)
    a = np.asarray(img, np.float32) / 255.0
    # slight lens softness (blend with a blurred copy)
    soft = np.asarray(img.filter(ImageFilter.GaussianBlur(1.05)), np.float32) / 255.0
    a = a * .58 + soft * .42
    # lamp falloff + colour temperature drift towards the edges
    f = _LAMP
    edge = np.clip(1 - f, 0, 1)
    tint = _WARM * (1 - edge * 1.6) + _COOL * (edge * 1.6)
    expo = 1.0 + r.normal(0, .014)            # rostrum exposure flicker, per frame
    a = a * np.clip(f, .3, 1.1) * tint * expo
    # gentle S-curve
    a = np.clip(a, 0, 1)
    a = a * a * (3 - 2 * a) * .30 + a * .70
    # grain: fine + clumpy
    g1 = r.normal(0, 1, (H, W)).astype(np.float32)
    g2 = np.asarray(Image.fromarray(r.integers(0, 255, (H // 3, W // 3), dtype=np.uint8)).resize((W, H), Image.BICUBIC),
                    np.float32) / 255 - .5
    lum = a.mean(2, keepdims=True)
    amp = .020 + .020 * (1 - np.abs(lum - .5) * 2)
    a = a + (g1[..., None] * amp * .8 + g2[..., None] * .05)
    # dust specks / lint on the rostrum glass
    for _ in range(int(r.integers(1, 5))):
        x, y = int(r.integers(0, W - 4)), int(r.integers(0, H - 4))
        s = int(r.integers(1, 3))
        a[y:y + s, x:x + s + int(r.integers(0, 3))] *= float(r.choice([0.55, 1.4]))
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
