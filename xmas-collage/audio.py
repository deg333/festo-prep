"""audio.py - small music-box tune + paper foley, driven by the animation's own event list."""
import sys, math, wave
import numpy as np
sys.path.insert(0, '/home/user/festo-prep/xmas-collage')

SR = 44100
import scene_main as _SM
DUR = _SM.TOTAL
N = int(SR * DUR)
rng = np.random.default_rng(7)


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bp_noise(n, lo, hi, r=rng):
    x = r.normal(0, 1, n)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.clip((f - lo) / (lo * .3 + 1), 0, 1) * np.clip((hi - f) / (hi * .3 + 1), 0, 1)
    y = np.fft.irfft(X * m, n)
    return y / (np.abs(y).max() + 1e-9)


def env_exp(n, a, tau):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / tau)


def put(buf, sig, t, pan=0.0, gain=1.0):
    i = int(round(t * SR))
    if i < 0:
        sig = sig[-i:]
        i = 0
    if i >= N or len(sig) == 0:
        return
    j = min(N, i + len(sig))
    seg = sig[:j - i] * gain
    l = math.cos((pan + 1) * math.pi / 4)
    r_ = math.sin((pan + 1) * math.pi / 4)
    buf[i:j, 0] += seg * l
    buf[i:j, 1] += seg * r_


# ------------------------------------------------------------ music box
def mbox(freq, dur=1.8, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    parts = [(1.0, 1.0, 1.25), (2.01, .30, .55), (3.02, .14, .30), (4.18, .07, .16), (5.9, .035, .09)]
    y = np.zeros(n)
    for ratio, a, tau in parts:
        f = freq * ratio
        if f > 15000:
            continue
        y += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / (tau * (1.2 if freq < 700 else 1.0)))
    y *= np.minimum(t / .0015, 1)
    click = bp_noise(int(.004 * SR), 3000, 9000) * np.exp(-np.arange(int(.004 * SR)) / (SR * .0012))
    y[:len(click)] += click * .25
    return y * vel


# ------------------------------------------------------------ foley
def flap(g):
    n = int(.14 * SR)
    y = bp_noise(n, 500, 2800) * env_exp(n, .004, .035)
    y *= (1 + .6 * np.sin(2 * np.pi * 55 * np.arange(n) / SR))
    return y * g


def slide(g, dur=.38):
    n = int(dur * SR)
    t = np.arange(n) / SR
    crack = bp_noise(n, 5, 40) ** 2
    y = bp_noise(n, 1800, 7500) * np.sin(np.pi * t / dur) ** 1.5 * (.4 + 1.8 * crack)
    return y * g


def pip(g, k):
    n = int(.09 * SR)
    t = np.arange(n) / SR
    f = 1500 + 90 * (k % 7)
    y = np.sin(2 * np.pi * f * t) * np.exp(-t / .018) * .5 + bp_noise(n, 2500, 8000) * np.exp(-t / .006) * .6
    return y * g


def tick(g):
    n = int(.03 * SR)
    t = np.arange(n) / SR
    return (bp_noise(n, 1800, 5500) * np.exp(-t / .004) + .5 * np.sin(2 * np.pi * 950 * t) * np.exp(-t / .008)) * g


def whoosh(g):
    n = int(.22 * SR)
    t = np.arange(n) / SR
    return bp_noise(n, 800, 3200) * np.sin(np.pi * t / .22) ** 2 * g


def clack(g):
    n = int(.07 * SR)
    t = np.arange(n) / SR
    return (bp_noise(n, 500, 3500) * np.exp(-t / .008) + .8 * np.sin(2 * np.pi * 430 * t) * np.exp(-t / .02)) * g


def click(g):
    n = int(.012 * SR)
    t = np.arange(n) / SR
    return bp_noise(n, 2500, 8000) * np.exp(-t / .002) * g


def gtick(g):
    n = int(.01 * SR)
    t = np.arange(n) / SR
    return bp_noise(n, 3000, 9000) * np.exp(-t / .0018) * g


def pat(g):
    n = int(.1 * SR)
    t = np.arange(n) / SR
    return (bp_noise(n, 300, 1600) * np.exp(-t / .012) + 1.1 * np.sin(2 * np.pi * 165 * t) * np.exp(-t / .03)) * g


def rip(g):
    n = int(.24 * SR)
    t = np.arange(n) / SR
    y = bp_noise(n, 1200, 7500) * (t / .24) ** .6 * np.exp(-((t - .22) / .06) ** 2 * 0 + 0)
    saw = ((t * 75) % 1.0)
    return y * (.35 + .65 * saw) * g


def press(g):
    n = int(.1 * SR)
    t = np.arange(n) / SR
    return (pat(1.0)[:n] * .8 + bp_noise(n, 2500, 7000) * np.exp(-t / .03) * .4) * g


def bell(freq, g):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for ratio, a, tau in ((1.0, 1.0, .9), (2.76, .55, .55), (5.4, .32, .32), (8.93, .16, .18), (13.3, .07, .1)):
        f = freq * ratio
        if f < 17000:
            y += a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / tau)
    sh = bp_noise(n, 5200, 9800) * np.exp(-t / .09) * (1 + .7 * np.sin(2 * np.pi * 38 * t))
    y += .35 * sh
    y *= np.minimum(t / .0008, 1)
    return y * g * .22


def reverb(sig, wet=.28, rt=1.15):
    n = int(rt * SR)
    t = np.arange(n) / SR
    out = np.zeros_like(sig)
    for ch in range(2):
        ir = rng.normal(0, 1, n) * np.exp(-t / (rt / 5.2))
        ir[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR))
        L = len(sig) + n
        sz = 1 << int(math.ceil(math.log2(L)))
        y = np.fft.irfft(np.fft.rfft(sig[:, ch], sz) * np.fft.rfft(ir, sz), sz)[:len(sig)]
        out[:, ch] = y
    out *= wet / (np.abs(out).max() + 1e-9) * np.abs(sig).max() * 1.6
    return sig + out


def main(out_path):
    import scene_main as SM
    SM.build_all_events()
    ev = SM.EV
    music = np.zeros((N, 2))
    foley = np.zeros((N, 2))
    # --- tune (original, C major pentatonic lullaby). eighth-note unit = half a rack stroke.
    U = SM.PERIOD / 2
    G0 = SM.T0 + SM.PERIOD * .25 - 16 * U + SM.OFF
    melody = [(0, 76, 2), (2, 79, 1), (3, 84, 3), (6, 83, 1), (7, 79, 1),
              (8, 81, 2), (10, 84, 1), (11, 88, 3), (14, 86, 1), (15, 84, 1),
              (16, 79, 2), (18, 76, 1), (19, 79, 1), (20, 81, 1), (21, 79, 1),
              (22, 84, 4), (22, 88, 4), (22, 91, 4), (22, 96, 4)]
    for (u, m, d) in melody:
        t = G0 + u * U + (0.045 * [84, 88, 91, 96].index(m) if (u == 22 and m in (88, 91, 96)) else 0)
        put(music, mbox(mtof(m), dur=1.9 if u < 22 else 2.4, vel=.9), t, pan=-.1 + (.002 * m) % .2, gain=.8)
    chords = {0: [48, 55, 60, 64], 1: [53, 57, 60, 65], 2: [55, 59, 62, 67]}
    for i in range(-15, 22):
        bar = min(max(i, 0) // 8, 2)
        notes = chords[bar]
        m = notes[[0, 2, 1, 3, 2, 3, 1, 2][i % 8]]
        put(music, mbox(mtof(m + 12), dur=1.3, vel=.55 if i >= 0 else .42), G0 + i * U, pan=.15, gain=.55)
    put(music, mbox(mtof(48), 2.4, .8), G0 + 22 * U, gain=.6)
    music = reverb(music, wet=.30)
    # --- foley + bells
    for (t, kind, a, b) in ev:
        if kind == 'flap':
            put(foley, flap(a), t, pan=-.2)
        elif kind == 'slide':
            put(foley, slide(a * .8, .4 if b == 0 else .3), t, pan=.1)
        elif kind == 'pip':
            put(foley, pip(a, int(b)), t, pan=((int(b) % 5) - 2) * .15)
        elif kind == 'tick':
            put(foley, tick(a * .8), t, pan=((int(b) % 5) - 2) * .12)
        elif kind == 'whoosh':
            put(foley, whoosh(a), t)
        elif kind == 'clack':
            put(foley, clack(a * .8), t, pan=-.4 if int(b) % 2 == 0 else .4)
        elif kind == 'click':
            put(foley, click(a * 1.2), t, pan=-.5 if int(b) % 2 == 0 else .5)
        elif kind == 'gtick':
            put(foley, gtick(a * 3.0), t, pan=0)
        elif kind == 'pat':
            put(foley, pat(a), t, pan=(int(b) - 7) * .06)
        elif kind == 'rip':
            put(foley, rip(a), t, pan=-.6 if int(b) % 2 == 0 else .6)
        elif kind == 'press':
            put(foley, press(a), t, pan=-.6 if int(b) % 2 == 0 else .6)
        elif kind == 'heel':
            put(foley, tick(a * 1.1), t, pan=b)
            put(foley, clack(a * .25), t + .004, pan=b)
        elif kind == 'shutter':
            put(foley, click(a * 2.2), t, pan=b)
            put(foley, click(a * 1.6), t + .05, pan=b)
            put(foley, pip(a * .6, 3), t + .07, pan=b)
        elif kind == 'thump':
            put(foley, pat(a * 1.2), t, pan=0)
        elif kind == 'bell':
            put(foley, bell(a, 1.0), t, pan=b)
    mix = music * .75 + foley * .85
    peak = np.abs(mix).max()
    mix = np.tanh(mix / peak * 1.35) / np.tanh(1.35) * .89
    fade = np.ones(N)
    fi, fo = int(.03 * SR), int(.6 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo) ** 1.5
    mix *= fade[:, None]
    pcm = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    with wave.open(out_path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print('wrote', out_path, 'events', len(ev))


if __name__ == '__main__':
    main(sys.argv[1])
