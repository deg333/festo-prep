"""
svg_export.py - vector version of the film: one self-animating SVG (SMIL), no raster images.
Every paper piece is an SVG path (scissor facets / torn deckle) + vector decoration; the same timeline
drives per-piece transform/visibility/variant/shadow keyframes, held on twos (12 poses/s).
"""
import sys, os, math, io, base64
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene_main as SM
import render as RN

NPOSE = int(SM.TOTAL * 12)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'christmas-collage.svg'


def f(x):
    s = '%.2f' % x
    return s.rstrip('0').rstrip('.') if '.' in s else s


def rgb(c):
    return 'rgb(%d,%d,%d)' % tuple(int(v) for v in c[:3])


def path_d(polys, holes=()):
    out = []
    for group, want_ccw in ((polys, True), (holes, False)):
        for p in group:
            p = np.asarray(p, float)
            if len(p) < 3:
                continue
            area = .5 * np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
            if (area > 0) != want_ccw:
                p = p[::-1]
            out.append('M' + ' '.join('%s %s' % (f(x), f(y)) for x, y in p) + 'Z')
    return ''.join(out)


def mat_str(M):
    return 'matrix(%s %s %s %s %s %s)' % (f(M[0, 0]), f(M[1, 0]), f(M[0, 1]), f(M[1, 1]), f(M[0, 2]), f(M[1, 2]))


class Defs:
    def __init__(self):
        self.parts = []
        self.n = 0
        self.fills = {}

    def uid(self, p):
        self.n += 1
        return '%s%d' % (p, self.n)

    def fill_for(self, vec):
        """paint server (or flat colour) approximating the paper stock"""
        kind, kw = vec['stock']
        base = rgb(vec['rgb'])
        key = (kind, repr(sorted(kw.items())), base)
        if key in self.fills:
            return self.fills[key]
        res = base
        if kind == 'marbled':
            pal = kw.get('pal', ((34, 66, 128), (62, 112, 185), (120, 172, 225), (210, 232, 246)))
            gid = self.uid('g')
            sc = kw.get('scale', 1.0)
            stops = ''.join('<stop offset="%s" stop-color="%s"/>' % (f(i / (len(pal) - 1)), rgb(c)) for i, c in enumerate(pal))
            self.parts.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="%d" y2="%d" spreadMethod="reflect">%s</linearGradient>'
                              % (gid, int(260 * max(sc, .6)), int(150 * max(sc, .6)), stops))
            res = 'url(#%s)' % gid
        elif kind == 'foil':
            gid = self.uid('g')
            self.parts.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="26" y2="14" spreadMethod="reflect">'
                              '<stop offset="0" stop-color="%s"/><stop offset=".5" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
                              % (gid, rgb([min(255, v * 1.18) for v in vec['rgb']]), base, rgb([v * .82 for v in vec['rgb']])))
            res = 'url(#%s)' % gid
        elif kind == 'graph':
            pid = self.uid('p')
            line = rgb(kw.get('line', (110, 185, 150)))
            self.parts.append('<pattern id="%s" width="35" height="35" patternUnits="userSpaceOnUse"><rect width="35" height="35" fill="%s"/>'
                              '<path d="M0 0H35M0 7H35M0 14H35M0 21H35M0 28H35M0 0V35M7 0V35M14 0V35M21 0V35M28 0V35" stroke="%s" stroke-width=".5" opacity=".45"/>'
                              '<path d="M0 0H35M0 0V35" stroke="%s" stroke-width=".9" opacity=".6"/></pattern>' % (pid, base, line, line))
            res = 'url(#%s)' % pid
        elif kind == 'origami':
            pid = self.uid('p')
            c1, c2 = rgb(kw.get('c1', (40, 90, 160))), rgb(kw.get('c2', (240, 236, 220)))
            cell = kw.get('cell', 22)
            m = kw.get('motif', 'diamond')
            shapes = ''
            for (ox, oy) in ((0, 0), (cell, cell)):
                cx, cy = ox + cell / 2, oy + cell / 2
                if m == 'diamond':
                    q = cell * .3
                    shapes += '<path d="M%s %sL%s %sL%s %sL%s %sZ" fill="%s"/>' % (f(cx), f(cy - q), f(cx + q), f(cy), f(cx), f(cy + q), f(cx - q), f(cy), c2)
                elif m == 'dot':
                    shapes += '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (f(cx), f(cy), f(cell * .2), c2)
                else:
                    pts = []
                    for i in range(8):
                        a = i * math.pi / 4
                        rr = cell * .34 if i % 2 == 0 else cell * .13
                        pts.append('%s,%s' % (f(cx + rr * math.cos(a)), f(cy + rr * math.sin(a))))
                    shapes += '<polygon points="%s" fill="%s"/>' % (' '.join(pts), c2)
            self.parts.append('<pattern id="%s" width="%d" height="%d" patternUnits="userSpaceOnUse"><rect width="%d" height="%d" fill="%s"/>%s</pattern>'
                              % (pid, cell * 2, cell * 2, cell * 2, cell * 2, c1, shapes))
            res = 'url(#%s)' % pid
        elif kind == 'newsprint':
            pid = self.uid('p')
            rows = ''.join('<rect x="%d" y="%d" width="%d" height="1.4" fill="#6a6a70" opacity=".55"/>' % (3 + (i * 7) % 11, 2 + i * 3.2, 14 + (i * 13) % 16)
                           for i in range(10))
            self.parts.append('<pattern id="%s" width="44" height="34" patternUnits="userSpaceOnUse"><rect width="44" height="34" fill="%s"/>%s'
                              '<rect x="2" y="1" width="34" height="5" fill="#3c3c42" opacity=".75"/></pattern>' % (pid, base, rows))
            res = 'url(#%s)' % pid
        elif kind == 'halftone':
            pid = self.uid('p')
            c1, c2 = rgb(kw.get('c1', (40, 120, 220))), rgb(kw.get('c2', (235, 60, 130)))
            gid = self.uid('g')
            self.parts.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="120" y2="90" spreadMethod="reflect">'
                              '<stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>' % (gid, c1, c2))
            self.parts.append('<pattern id="%s" width="3.6" height="3.6" patternUnits="userSpaceOnUse"><rect width="3.6" height="3.6" fill="url(#%s)"/>'
                              '<circle cx="1.8" cy="1.8" r="1.05" fill="#f3efe4" opacity=".55"/></pattern>' % (pid, gid))
            res = 'url(#%s)' % pid
        elif kind == 'flock':
            pid = self.uid('p')
            self.parts.append('<pattern id="%s" width="22" height="22" patternUnits="userSpaceOnUse"><rect width="22" height="22" fill="%s"/>'
                              '<g fill="#f6f8fa" opacity=".85"><circle cx="3" cy="4" r="1.1"/><circle cx="13" cy="9" r="1.3"/><circle cx="7" cy="17" r="1"/><circle cx="19" cy="18" r="1.2"/><circle cx="17" cy="2" r=".8"/></g></pattern>'
                              % (pid, base))
            res = 'url(#%s)' % pid
        elif kind == 'bauble':
            gid = self.uid('g')
            c = vec['rgb']
            self.parts.append('<radialGradient id="%s" cx=".5" cy=".5" r=".55" fx=".38" fy=".33">'
                              '<stop offset="0" stop-color="#ffffff"/><stop offset=".18" stop-color="%s"/><stop offset=".6" stop-color="%s"/>'
                              '<stop offset=".9" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>'
                              % (gid, rgb([min(255, v * .5 + 140) for v in c]), rgb([v * .9 for v in c]), rgb([v * .42 for v in c]), rgb([v * .3 + 40 for v in c])))
            res = 'url(#%s)' % gid
        elif kind == 'sequin':
            pid = self.uid('p')
            self.parts.append('<pattern id="%s" width="9" height="7" patternUnits="userSpaceOnUse"><rect width="9" height="7" fill="%s"/>'
                              '<g fill="%s" stroke="%s" stroke-width=".4"><circle cx="2.2" cy="1.8" r="2.4"/><circle cx="6.7" cy="1.8" r="2.4"/><circle cx="4.5" cy="5.3" r="2.4"/><circle cx="0" cy="5.3" r="2.4"/><circle cx="9" cy="5.3" r="2.4"/></g>'
                              '<g fill="#fff" opacity=".6"><circle cx="1.5" cy="1.1" r=".55"/><circle cx="6.0" cy="1.0" r=".45"/><circle cx="3.9" cy="4.5" r=".6"/></g>'
                              '<g fill="%s" opacity=".9"><circle cx="7.2" cy="2.4" r=".9"/><circle cx="1" cy="5.8" r=".8"/></g></pattern>'
                              % (pid, rgb([v * .3 for v in vec['rgb']]), base, rgb([v * .55 for v in vec['rgb']]), rgb([min(255, v * 1.5 + 60) for v in vec['rgb']])))
            res = 'url(#%s)' % pid
        elif kind == 'velvet':
            gid = self.uid('g')
            self.parts.append('<linearGradient id="%s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="34" y2="3" spreadMethod="reflect">'
                              '<stop offset="0" stop-color="%s"/><stop offset=".35" stop-color="%s"/><stop offset=".62" stop-color="%s"/><stop offset=".78" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
                              % (gid, rgb([v * .30 for v in vec['rgb']]), rgb([v * .85 for v in vec['rgb']]), rgb([min(255, v * 1.15 + 20) for v in vec['rgb']]),
                                 rgb([min(255, v * 1.2 + 70) for v in vec['rgb']]), rgb([v * .45 for v in vec['rgb']])))
            res = 'url(#%s)' % gid
        elif kind == 'fuzz':
            pid = self.uid('p')
            self.parts.append('<pattern id="%s" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="%s"/>'
                              '<g stroke="#cfe89a" stroke-width=".9" stroke-linecap="round" opacity=".7"><path d="M1 2L1.6 5"/><path d="M4 1L4.3 4"/><path d="M7 3L7.6 6.5"/><path d="M2.5 7L3 9.6"/><path d="M8.5 8L9 10"/></g>'
                              '<g stroke="%s" stroke-width="1" stroke-linecap="round" opacity=".7"><path d="M5 5.5L5.4 8"/><path d="M9 0L9.3 2"/><path d="M0 6L.3 8.4"/></g></pattern>'
                              % (pid, base, rgb([v * .5 for v in vec['rgb']])))
            res = 'url(#%s)' % pid
        self.fills[key] = res
        return res


def deco_svg(ops):
    out = []
    for op in ops:
        k = op[0]
        if k == 'line':
            _, pts, col, w = op
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"/>'
                       % (' '.join('%s,%s' % (f(x), f(y)) for x, y in pts), rgb(col), f(w)))
        elif k == 'poly':
            _, pts, col = op
            out.append('<polygon points="%s" fill="%s"/>' % (' '.join('%s,%s' % (f(x), f(y)) for x, y in pts), rgb(col)))
        elif k == 'ellipse':
            _, cx, cy, rx, ry, fill, outline, w = op
            out.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
                       % (f(cx), f(cy), f(rx), f(ry), rgb(fill) if fill else 'none', rgb(outline) if outline else 'none', f(w)))
        elif k == 'arc':
            _, cx, cy, rx, ry, a0, a1, col, w = op
            x0, y0 = cx + rx * math.cos(math.radians(a0)), cy + ry * math.sin(math.radians(a0))
            x1, y1 = cx + rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1))
            large = 1 if (a1 - a0) % 360 > 180 else 0
            out.append('<path d="M%s %sA%s %s 0 %d 1 %s %s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
                       % (f(x0), f(y0), f(rx), f(ry), large, f(x1), f(y1), rgb(col), f(w)))
    return ''.join(out)


def decompose(M):
    a, b, c, d = M[0, 0], M[1, 0], M[0, 1], M[1, 1]
    det = a * d - b * c
    sx = math.hypot(a, b) or 1e-9
    ux, uy = a / sx, b / sx
    sk = ux * c + uy * d
    c2, d2 = c - ux * sk, d - uy * sk
    sy = math.hypot(c2, d2)
    if det < 0:
        sy = -sy
    rot = math.degrees(math.atan2(uy, ux))
    skew = math.degrees(math.atan2(sk, abs(sy) if sy else 1e-9)) * (1 if sy > 0 else -1) * 0 + math.degrees(math.atan(sk / sy)) if sy else 0.0
    return M[0, 2], M[1, 2], rot, skew, sx, sy


def tf_anims(Ms, dur):
    """discrete per-pose matrices -> additive translate/rotate/skewX/scale animateTransform tracks"""
    parts = [decompose(M) for M in Ms]
    out = []
    def track(typ, vals):
        if len(set(vals)) == 1 and vals[0] in ('0', '0 0', '1', '1 1'):
            return
        out.append('<animateTransform attributeName="transform" type="%s" additive="sum" calcMode="discrete" dur="%ss" repeatCount="indefinite" values="%s"/>'
                   % (typ, f(dur), ';'.join(vals)))
    track('translate', ['%s %s' % (f(p[0]), f(p[1])) for p in parts])
    track('rotate', [f(p[2]) for p in parts])
    track('skewX', [f(p[3]) for p in parts])
    track('scale', ['%s %s' % (f(p[4]), f(p[5])) for p in parts])
    return ''.join(out)


def anim(attr, vals, dur):
    return '<animate attributeName="%s" calcMode="discrete" dur="%ss" repeatCount="indefinite" values="%s"/>' % (attr, f(dur), ';'.join(vals))


def main():
    W_ = SM.build_world()
    nodes = [n for n in SM.NODES]
    # ---- sample every pose
    data = {n.id: dict(vis=[], vi=[], M=[], al=[], lift=[]) for n in nodes}
    cams = []
    for k in range(NPOSE):
        t = k / 12.0
        cam, flat = SM.animate(W_, t)
        cams.append((cam, flat))
        memo = {}
        for n in nodes:
            d = data[n.id]
            d['vis'].append(bool(n.vis))
            d['vi'].append(n.vi)
            d['al'].append(n.alpha)
            d['lift'].append(max(0.0, n.eff_lift()))
            M = n.world(memo)
            r = RN._hash_rng(n.id, k)
            ja = n.jitter * (1 - .35 * flat)
            jx, jy, jr = r.normal(0, ja * .55), r.normal(0, ja * .55), r.normal(0, .10 * ja)
            M = M @ RN.R(jr)
            M = M.copy()
            M[0, 2] += jx
            M[1, 2] += jy
            d['M'].append(M)
    dur = SM.TOTAL
    defs = Defs()
    sprite_ids = {}
    body_defs = []

    def sprite_def(sp):
        if id(sp) in sprite_ids:
            return sprite_ids[id(sp)]
        v = sp.vec
        sid = defs.uid('s')
        outer = path_d(v['outer'], v['holes'])
        pid = sid + 'o'
        body = '<path id="%s" d="%s"/>' % (pid, outer)
        g = ''
        if v['stock'][0] == 'image':
            kw = v['stock'][1]
            buf = io.BytesIO()
            kw['img'].convert('RGB').save(buf, 'JPEG', quality=86)
            uri = 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()
            cid = sid + 'c'
            w_, h_ = kw['img'].size
            g += '<clipPath id="%s"><use href="#%s"/></clipPath>' % (cid, pid)
            g += '<g clip-path="url(#%s)"><image href="%s" x="%s" y="%s" width="%s" height="%s" preserveAspectRatio="none"/></g>' % (
                cid, uri, f(kw['tlx']), f(kw['tly']), f(w_ * kw['s']), f(h_ * kw['s']))
            g += '<use href="#%s" fill="none" stroke="#000" stroke-opacity=".16" stroke-width=".7"/>' % pid
            defs.parts.append(body)
            defs.parts.append('<g id="%s">%s</g>' % (sid, g))
            sprite_ids[id(sp)] = (sid, pid, v['alpha'])
            return sprite_ids[id(sp)]
        fillp = defs.fill_for(v)
        if v['style'] == 'torn' and v['inner'] is not None:
            inner = path_d(v['inner'], v['holes'])
            cid = sid + 'c'
            g += '<use href="#%s" fill="#f2efe8"/>' % pid
            g += '<clipPath id="%s"><path d="%s"/></clipPath>' % (cid, inner)
            g += '<g clip-path="url(#%s)"><path d="%s" fill="%s"/>%s</g>' % (cid, inner, fillp, deco_svg(v['ops']))
        else:
            cid = sid + 'c'
            g += '<use href="#%s" fill="%s"/>' % (pid, fillp)
            if v['ops']:
                g += '<clipPath id="%s"><use href="#%s"/></clipPath><g clip-path="url(#%s)">%s</g>' % (cid, pid, cid, deco_svg(v['ops']))
        g += '<use href="#%s" fill="none" stroke="#000" stroke-opacity=".16" stroke-width=".7"/>' % pid
        defs.parts.append(body)
        defs.parts.append('<g id="%s">%s</g>' % (sid, g))
        sprite_ids[id(sp)] = (sid, pid, v['alpha'])
        return sprite_ids[id(sp)]

    layer_groups = {}
    order = sorted(nodes, key=lambda n: (n.layer, n.z, n.id))
    filters = []
    for n in order:
        d = data[n.id]
        if not any(d['vis']):
            continue
        # per-pose strings
        Ms = [mat_str(M) for M in d['M']]
        static_M = len(set(Ms)) == 1
        lifts = d['lift']
        flats = [c[1] for c in cams]
        eff = [l * (1 - .55 * fl) for l, fl in zip(lifts, flats)]
        sig = [(.65 + .5 * l) for l in eff]
        offs = [((.45 + .42 * l), (.75 + .66 * l)) for l in eff]
        el = []
        # wrapper (display)
        wrap_attr = ''
        wrap_anim = ''
        vis = d['vis']
        if not all(vis):
            wrap_anim = anim('display', ['inline' if v else 'none' for v in vis], dur)
        # shadow
        shadow = ''
        if n.shadow:
            fid = 'f%d' % n.id
            sig_vals = [f(max(.5, s)) for s in sig]
            sa = anim('stdDeviation', sig_vals, dur) if len(set(sig_vals)) > 1 else ''
            sig0 = sig_vals[0] if not sa else sig_vals[0]
            filters.append('<filter id="%s" x="-30%%" y="-30%%" width="160%%" height="160%%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="%s">%s</feGaussianBlur></filter>' % (fid, sig0, sa))
            ov = ['translate(%s %s)' % (f(a), f(b)) for a, b in offs]
            oa = ('<animateTransform attributeName="transform" type="translate" calcMode="discrete" dur="%ss" repeatCount="indefinite" values="%s"/>' % (f(dur), ';'.join('%s %s' % (f(a), f(b)) for a, b in offs))) if len(set(ov)) > 1 else ''
            ot = ov[0] if not oa else ov[0]
            sh_parts = []
            for vi, sp in enumerate(n.sprites):
                sid, pid, al = sprite_def(sp)
                vv = [(v and (i == vi)) for v, i in zip(vis, d['vi'])]
                a = anim('display', ['inline' if x else 'none' for x in vv], dur) if len(set(vv)) > 1 else ''
                disp = '' if (not a and vv[0]) else (' display="none"' if not a else '')
                if not any(vv):
                    continue
                sh_parts.append('<use href="#%s" fill="#161422"%s>%s</use>' % (pid, disp, a))
            if sh_parts:
                mt = '' if not static_M else ' transform="%s"' % Ms[0]
                ma = '' if static_M else tf_anims(d['M'], dur)
                shadow = ('<g transform="%s" filter="url(#%s)" opacity="%s">%s<g%s>%s%s</g></g>'
                          % (ot, fid, f(.55 * (1 if n.alpha >= .99 else n.alpha * .6)), oa, mt, ma, ''.join(sh_parts)))
        body_parts = []
        for vi, sp in enumerate(n.sprites):
            sid, pid, al = sprite_def(sp)
            vv = [(v and (i == vi)) for v, i in zip(vis, d['vi'])]
            if not any(vv):
                continue
            a = anim('display', ['inline' if x else 'none' for x in vv], dur) if len(set(vv)) > 1 else ''
            disp = '' if (not a and vv[0]) else (' display="none"' if not a else '')
            body_parts.append('<use href="#%s"%s>%s</use>' % (sid, disp, a))
        mt = '' if not static_M else ' transform="%s"' % Ms[0]
        ma = '' if static_M else tf_anims(d['M'], dur)
        alp = d['al']
        sp_alpha = n.sprites[0].vec['alpha']
        ao = ''
        if len(set(alp)) > 1:
            ao = anim('opacity', [f(a * sp_alpha) for a in alp], dur)
        opacity = '' if (ao or (alp[0] * sp_alpha) > .99) else ' opacity="%s"' % f(alp[0] * sp_alpha)
        body = '<g%s%s>%s%s</g>' % (mt, opacity, ma + ao, ''.join(body_parts))
        node_svg = '<g>%s%s%s</g>' % (wrap_anim, shadow, body)
        layer_groups.setdefault(n.layer, []).append(node_svg)
    # ---- layer cameras
    layers = []
    for L in sorted(layer_groups):
        vals = []
        for (cam, flat) in cams:
            LM, s = RN.layer_matrix(L, cam, flat)
            vals.append(LM)
        blur = {1: .5, 4: 1.3}.get(L)
        fa = ' filter="url(#blur%d)"' % L if blur else ''
        if blur:
            filters.append('<filter id="blur%d" x="-5%%" y="-5%%" width="110%%" height="110%%"><feGaussianBlur stdDeviation="%s"/></filter>' % (L, blur))
        layers.append('<g id="layer%d"%s>%s%s</g>' % (L, fa, tf_anims(vals, dur), ''.join(layer_groups[L])))
    overlay = (
        '<radialGradient id="vig" cx=".46" cy=".40" r=".72" fx=".46" fy=".40"><stop offset=".45" stop-color="#0a0818" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#0a0818" stop-opacity=".62"/></radialGradient>'
        '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="1">'
        '<animate attributeName="seed" calcMode="discrete" dur="0.5s" repeatCount="indefinite" values="1;2;3;4;5;6;7;8;9;10;11;12"/></feTurbulence>'
        '<feColorMatrix type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 1.6 -.55"/></filter>'
        '<filter id="paper" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035 .05" numOctaves="3" seed="7"/>'
        '<feColorMatrix type="matrix" values="0 0 0 0 .35  0 0 0 0 .3  0 0 0 0 .25  0 0 0 .9 -.35"/></filter>')
    svg = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1280 720" width="1280" height="720" '
           'preserveAspectRatio="xMidYMid slice">\n<title>Christmas paper collage (vector, animated)</title>\n'
           '<defs>%s%s%s</defs>\n<rect width="1280" height="720" fill="#6e5c48"/>\n<g id="film" clip-path="url(#frame)">%s</g>\n'
           '<rect width="1280" height="720" filter="url(#paper)" opacity=".5" style="mix-blend-mode:multiply"/>\n'
           '<rect width="1280" height="720" fill="url(#vig)"/>\n'
           '<rect width="1280" height="720" filter="url(#grain)" opacity=".35" style="mix-blend-mode:overlay"/>\n</svg>\n'
           % ('<clipPath id="frame"><rect width="1280" height="720"/></clipPath>' + ''.join(filters), ''.join(defs.parts), overlay, ''.join(layers)))
    with open(OUT, 'w') as fh:
        fh.write(svg)
    print('wrote', OUT, '%.1f MB' % (len(svg) / 1e6), 'nodes', sum(len(v) for v in layer_groups.values()))


if __name__ == '__main__':
    main()
