import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS, DUR = 1280, 720, 30, 8
N, HZ = FPS * DUR, 450
rng = np.random.default_rng(7)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
ease = lambda x: x * x * (3 - 2 * x)
mix = lambda a, b, u: a + (b - a) * u
C = lambda *k: np.array(k, np.float32)
# (time, sky top, sky horizon, sun colour): sunset -> dusk -> night
KEYS = [(0, C(70, 95, 165), C(255, 178, 105), C(255, 236, 180)),
        (.5, C(45, 38, 100), C(250, 105, 95), C(255, 170, 110)),
        (1, C(7, 10, 34), C(48, 50, 100), C(150, 90, 110))]
RIDGES = [(385, 60, .0042, .25, 6), (425, 48, .0065, .5, 14), (462, 34, .0095, .8, 28)]  # y, amp, freq, darkness, parallax px
PHASE = rng.uniform(0, 6.28, (3, 6))
STARS = np.c_[rng.uniform(0, W, 260), rng.uniform(0, 330, 260), rng.uniform(.3, 1, 260), rng.uniform(0, 6.28, 260)]
LANTERNS = np.c_[rng.uniform(60, W - 60, 26), rng.uniform(.3, .95, 26), rng.uniform(7, 19, 26), rng.uniform(0, 6.28, 26)]

def palette(u):
    a, b = (KEYS[0], KEYS[1]) if u < .5 else (KEYS[1], KEYS[2])
    v = ease((u - a[0]) / .5)
    return [mix(p, q, v) for p, q in zip(a[1:], b[1:])]

def ridge(k, u):
    y, amp, f, _, par = RIDGES[k]
    x = np.arange(W) + par * u * 4
    return y - amp * sum(np.sin(x * f * 1.9 ** o + PHASE[k, o]) / 1.8 ** o for o in range(6))

def frame(t):
    u = t / DUR
    top, hor, sun = palette(u)
    im = mix(top, hor, np.clip(Y / HZ, 0, 1)[..., None] ** 1.6)
    sx, sy = 830, mix(250, 500, ease(u))
    r = np.hypot(X - sx, Y - sy)[..., None]
    im += sun * (.55 * np.exp(-r / 150) + .2 * np.exp(-r / 420)) * (1 - .8 * u)
    im = mix(im, np.maximum(im, sun * 1.35), np.clip(46 - r, 0, 1))
    night = ease(np.clip((u - .4) / .45, 0, 1))
    for x, y, b, p in STARS:
        i, j = int(y), int(x)
        im[i:i + 2, j:j + 2] += 210 * night * b * (.7 + .3 * np.sin(4 * t + p))
    for k, (_, _, _, dark, _) in enumerate(RIDGES):
        m = np.clip(Y - ridge(k, u)[None], 0, 1)[..., None]
        im = mix(im, mix(hor, top * .28, dark), m)
    glow = Image.new('RGB', (W, H)); d = ImageDraw.Draw(glow)
    for x, y0, s, p in LANTERNS:
        a = ease(np.clip((u - .22 - .25 * y0) / .15, 0, 1))
        ly = HZ + 20 - 560 * max(0, u - .2 - .25 * y0) * (s / 13); lx = x + 14 * np.sin(t * .8 + p)
        c = tuple(int(v * a * (.88 + .12 * np.sin(7 * t + p))) for v in (255, 158, 66))
        d.polygon([(lx - s * .62, ly - s), (lx + s * .62, ly - s), (lx + s * .45, ly + s), (lx - s * .45, ly + s)], fill=c)
    im = im + np.asarray(glow, np.float32) + 1.6 * np.asarray(glow.filter(ImageFilter.GaussianBlur(16)), np.float32)
    # lake: mirror of the upper picture, rippled more strongly towards the viewer
    n = H - HZ; dy = np.arange(n)[:, None]; xs = np.arange(W)[None]
    q = dy / n
    rip = np.sin(900 / (dy + 22) * 2.2 + t * 2.6) + .6 * np.sin(xs * .02 + dy * .35 - t * 2)
    sy_ = np.clip(HZ - 1 - dy * 1.5 + rip * (1 + 7 * q), 0, HZ - 1).astype(int)
    sx_ = np.clip(xs + rip * (2 + 12 * q), 0, W - 1).astype(int)
    im[HZ:] = im[sy_, sx_] * (.72 - .25 * q[..., None]) + top * .12
    return np.clip(im + GRAIN, 0, 255).astype(np.uint8)
GRAIN = rng.normal(0, 1.6, (H, W, 1)).astype(np.float32)

if __name__ == '__main__':
    k, n = int(sys.argv[1]), int(sys.argv[2])  # contiguous CPU segment k of n
    for i in range(N * k // n, N * (k + 1) // n): sys.stdout.buffer.write(frame(i / FPS).tobytes())
