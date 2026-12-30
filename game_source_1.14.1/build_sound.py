"""คลังเสียงของเกม: ตัด ผสม ปรับระดับเสียงจริง (CC0) และเครื่องดนตรี FluidR3 แล้วเก็บเป็นไฟล์ opus 3 ชุด + ตารางตำแหน่ง
แหล่ง: npm game-sound-effects (Kenney, OpenGameArt, Freesound ผ่าน FSD50K = CC0), @fastmotion/sfx (CC0), FluidR3 GM (CC BY 3.0, Frank Wen)"""
import base64, json, os, re, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly, fftconvolve
SR = 48000
DL = '/home/claude/work/snd/dl/'
G = DL + 'game-sound-effects/package/public/sounds/'
K = DL + '_fastmotion_sfx/package/sounds/'
OUT, JS = sys.argv[1], sys.argv[2]
R = np.random.RandomState(5)
_c = {}


def load(p):
    if p not in _c:
        q = next(x for x in (G + p + '.mp3', K + p + '.flac', G + 'opengameart/' + p + '.mp3', G + 'freesound/' + p + '.mp3', G + 'rpg-audio/' + p + '.mp3', G + 'impact-sounds/' + p + '.mp3') if os.path.exists(x))
        r = subprocess.run(['ffmpeg', '-v', 'error', '-i', q, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        _c[p] = np.frombuffer(r, np.float32).astype(float)
    return _c[p].copy()


def filt(x, lo=None, hi=None, n=2):
    if hi: x = sosfilt(butter(n, min(hi, SR * .48), 'low', fs=SR, output='sos'), x)
    if lo: x = sosfilt(butter(n, lo, 'high', fs=SR, output='sos'), x)
    return x


def pitch(x, r):
    return x if r == 1 else np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)


def cut(x, a, b, fi=.003, fo=.05):
    y = x[int(a * SR):int(b * SR)].copy()
    n, m = int(fi * SR), min(int(fo * SR), len(y))
    y[:n] *= np.linspace(0, 1, n)
    y[-m:] *= np.linspace(1, 0, m) ** 1.5
    return y


def trim(x, th=.02):
    k = np.flatnonzero(np.abs(x) > np.abs(x).max() * th)
    return x[max(0, k[0] - 96):k[-1] + 1]


def P(name, g=1, r=1, at=0, lo=None, hi=None, a=None, b=None, fo=.05):
    """ชิ้นเสียงหนึ่งชั้น"""
    x = load(name)
    if a is not None: x = cut(x, a, b if b else len(x) / SR, fo=fo)
    x = trim(filt(pitch(x, r), lo, hi))
    x = x / np.abs(x).max()
    return at, x * g


def mix(*L, fo=.06, mx=None):
    n = max(int(a * SR) + len(x) for a, x in L)
    y = np.zeros(n)
    for a, x in L:
        i = int(a * SR)
        y[i:i + len(x)] += x
    if mx: y = y[:int(mx * SR)]
    m = min(int(fo * SR), len(y))
    y[-m:] *= np.linspace(1, 0, m) ** 1.5
    return y


def loud(x, db):
    """ระดับดังตามช่วงดังสุด 60 มิลลิวินาที คุมยอดไม่ให้แตก"""
    w = int(.06 * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(w) / w, 'same').max())
    x = x * 10 ** (db / 20) / e
    p = np.abs(x).max()
    return np.tanh(x * 1.1) / 1.1 if p > .7 else x


tt = lambda d: np.arange(int(d * SR)) / SR


def body(f0, f1, d, k=9):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * k)


def pluck(f, d, damp=.992):
    n = int(SR / f)
    b = R.uniform(-1, 1, n)
    y = np.zeros(int(d * SR))
    for i in range(0, len(y), n):
        m = min(n, len(y) - i)
        y[i:i + m] = b[:m]
        b = damp * .5 * (b + np.roll(b, 1))
    return y


# ---------- เสียงประกอบ ----------
FX = {}
def add(k, x, db=-14): FX.setdefault(k, []).append(loud(x, db))

for i in range(5):
    add('step_grass', mix(P(f'footstep_grass_00{i}', 1), P(f'footstep0{i}', .35, 1.05)), -20)
    add('step_dirt', mix(P(f'footstep0{i}', 1, 1.1), P(f'footstep_snow_00{i}', .28, 1.15, lo=500)), -20)
    add('step_wood', mix(P(f'footstep_wood_00{i}', 1, .95), P(f'footstep0{i + 5}', .3)), -19)
    add('step_stone', mix(P(f'footstep_concrete_00{i}', 1, .96), P(f'footstep0{i + 5}', .25)), -20)
for a, b in (('splash-2', 1.1), ('splash-5', 1.15), ('splash-4', 1), ('splash-1', 1.05)): add('step_water', mix(P(a, 1, b, hi=6500), mx=.5), -20)
for i in range(4):
    r = (.92, 1, 1.07, 1.14)[i]
    add('hoof_soft', mix(P(f'impactSoft_medium_00{i}', 1, 1.1 * r), P(f'footstep0{i}', .5, 1.2), P(f'footstep_grass_00{i}', .25, 1.2)), -18)
    add('hoof_stone', mix(P(f'impactWood_medium_00{i}', 1, 1.25 * r), P(f'impactMining_00{i}', .22, 1.5, lo=900), P(f'footstep0{i}', .4)), -18)
    add('hoof_wood', mix(P(f'impactPlank_medium_00{i}', 1, .95 * r), P(f'footstep0{i}', .5)), -17)
for i in (1, 4): add('stomp', mix(P(f'ground_slam-{i}', 1, .62), P('drum-4', .7, .8, hi=240), (0, body(70, 36, .5) * .9), P(f'footstep_grass_00{i}', .25, .6)), -13)
add('stomp', mix(P('ground_slam-3', .7, .55, hi=1400), P('drum-3', .8, .72, hi=260), (0, body(64, 33, .5))), -13)
for a, r in (('swishes-and-zips/swish-medium', .86), ('swishes-and-zips/swish-hard', .92), ('whooshes/whoosh-fast-medium', 1.05), ('whooshes/whoosh-fast-hard', 1.12)): add('swing', mix(P(a, 1, r), P('knifeSlice', .10, 1.3, lo=2500), mx=.55), -18)
for a, r in (('whooshes/whoosh-medium-hard', .9), ('whooshes/whoosh-fast-hard', .72), ('whooshes/whoosh-medium-medium', .8)): add('heavy', mix(P(a, 1, r), P('swishes-and-zips/swish-hard', .5, .7, at=.06), mx=.95), -15)
for i in range(5):
    add('hit', mix(P(f'impactPunch_medium_00{i}', 1, .95), P(('knifeSlice', 'knifeSlice2')[i % 2], .22, 1.25, a=(.12, 0)[i % 2], b=(.36, .2)[i % 2], fo=.12), (0, body(150, 60, .16, 22) * .5)), -14)
    add('metal', mix(P(f'impactMetal_medium_00{i}', 1, 1.12), P(f'impactPlate_light_00{i}', .5, 1.2), P(('drawKnife1', 'drawKnife2')[i % 2], .22, 1.1)), -17)
for i in range(3): add('crit', mix(P(f'impactPunch_heavy_00{i}', 1, .85), P(f'impactPlate_heavy_00{i}', .42, .95), P('knifeSlice2', .4, .9), (0, body(120, 42, .34, 11) * .9)), -11)
for i in range(4): add('block', mix(P(f'impactPlank_medium_00{i}', 1, .85), P(f'impactMetal_heavy_00{i}', .55, 1.05), P(f'impactWood_heavy_00{i}', .5, .8)), -13)
for i in range(3): add('hurt', mix(P(f'impactSoft_heavy_00{i}', 1, .9), P(f'impactPunch_heavy_00{i + 1}', .5, .8, hi=2400), P(('breath-1', 'breath-2', 'gasp-2')[i], .35, .82, at=.05)), -13)
for i in range(3): add('bow', mix((0, filt(pluck((118, 132, 108)[i], .3, .985), 90, 2600) * .5 * np.exp(-tt(.3) * 14)), P('creak3', .2, 1.3), P('swishes-and-zips/swish-soft', .75, 1.35 + i * .1, at=.025), P('impactWood_light_000', .3, 1.4)), -17)
for i in range(3): add('thunk', mix(P(f'impactWood_light_00{i}', 1, .8), P('knifeSlice', .3, 1.4)), -18)
for i, r in enumerate((1, .9, 1.08)):                              # ปืนดินดำ: นกสับ ดินหู แล้วตูม
    add('gun', mix(P('metalClick', .12, 1.1, a=0, b=.12), P('gunshot-2', 1, r * .92, at=.05, a=0, b=.62, fo=.3), P('booms-and-bass/boom-hit-medium', .55, 1.1, at=.05, hi=400), P('gunshot-3', .30, r * .8, at=.05, hi=3200, a=0, b=.65, fo=.3), P('thunder-1', .22, 1.7, at=.12, hi=1400), mx=2.2, fo=.9), -9)
for i, r in enumerate((1, .88)): add('cannon', mix(P('gunshot-2', .8, .5 * r, a=0, b=.62, fo=.3), P('cinematic-hits/cinematic-slam-massive', .9, .9 * r, hi=1600), P('booms-and-bass/boom-hit-strong', 1, r), P('thunder-1', .4, 1.1, at=.15), mx=3.2, fo=1.4), -7)
for i in (1, 3, 4): add('orb', mix(P(f'magic-{i}', 1, .9), P('shimmers/shimmer-short-soft', .3), mx=1.3, fo=.4), -17)
for i, r in enumerate((.8, .68)): add('fire', mix(P('whooshes/whoosh-slow-hard', .8, r), P('campfire-2', .9, .9, at=.12, a=.2, b=1.8, fo=.7), (0, body(90, 40, .6, 5) * .5), mx=1.7, fo=.6), -13)
add('spin', mix(*[P(('swishes-and-zips/swish-hard', 'whooshes/whoosh-fast-hard')[i % 2], .9, .78 + i * .06, at=i * .11) for i in range(4)]), -14)
for i in range(3): add('dash', mix(P('whooshes/whoosh-fast-soft', 1, .85 + i * .08), P(f'cloth{i + 1}', .4, 1.1), P(f'footstep_grass_00{i}', .3)), -18)
add('buff', mix(P('shimmers/shimmer-medium-bright', .7), P('magic-5', .5, .85), P('impactBell_heavy_000', .28, .75)), -17)
add('heal', mix(P('drink-3', .5), P('shimmers/shimmer-medium-soft', 1, at=.25), P('magic-3', .3, .9, at=.2)), -18)
for a in ('handleCoins', 'handleCoins2', 'money/money-coin-drop'): add('coin', mix(P(a, 1, .95), mx=.9), -21)
for a, r in (('foley/foley-wood-touch', 1), ('impactWood_light_002', 1.25), ('impactWood_light_004', 1.35)): add('ui', mix(P(a, 1, r), mx=.25), -24)
add('deny', mix(P('impactWood_medium_002', 1, .8), P('impactWood_medium_003', .9, .68, at=.14)), -20)
add('warp', mix(P('reverse-whooshes/reverse-whoosh-medium-strong', .8), P('magic-4', .5, .8, at=.35), P('impactBell_heavy_001', .4, .5, at=.75), mx=3, fo=.8), -14)
for i in (1, 4, 5, 2): x = load(f'rooster-{i}'); add('rooster', filt(x, 280)[:int(3.6 * SR)] * np.r_[np.ones(max(0, min(len(x), int(3.6 * SR)) - 9600)), np.linspace(1, 0, min(9600, len(x)))], -17)
for i in (1, 2, 3): add('cluck', mix(P(f'chicken-{i}', 1, lo=250), mx=1.3), -17)
for i, r in ((1, .74), (2, .7), (3, .76)): add('boar', mix(P(f'pig-{i}', 1, r), P('roar-5', .35, .9), mx=1.5, fo=.3), -14)
for i, r in ((4, .85), (3, .95)): add('squeal', mix(P(f'pig-{i}', 1, r), mx=1.6, fo=.3), -14)
for i, r in ((4, .72), (1, .95), (3, 1.05)): add('tiger', mix(P(f'roar-{i}', 1, r), P('roar-5', .6, .7), P('hiss-3', .12, .55, hi=5000), mx=2.2, fo=.5), -10)
for i in range(2): add('bat', mix(P('wing_flap-2', 1, 1.5 + i * .2), P('wing_flap-2', .7, 1.7, at=.13), P('seagull-4', .28, 2.1 + i * .3, lo=3000)), -20)
add('hissy', mix(P('hiss-1', .8, .55), P('hiss-4', .5, .7, at=.25), P('roar-2', .9, .85), mx=2.4, fo=.7), -12)
for i in (3, 2, 5): add('row', mix(P(f'splash-{i}', 1, .8, hi=3800), P('creak2', .15, .8), mx=1.1, fo=.4), -20)
add('horse', mix(P('horse-1', 1)), -13); add('horse', mix(P('horse-1', 1, .9)), -13)
def eleph(n, r, lo):                                              # ช้างร้อง: แตรจริงดัดเสียงโค้งขึ้นลง เติมเสียงสั่นและคำราม
    x = trim(load(n)); L = int(1.7 * SR); x = np.resize(np.r_[x, x[::-1]], L * 2)
    t = np.linspace(0, 1, L); rate = r * (.72 + .5 * np.sin(np.pi * np.clip(t * 1.15, 0, 1)) ** .7 + .025 * np.sin(2 * np.pi * 31 * t * 1.7))
    y = np.interp(np.cumsum(rate), np.arange(len(x)), x); y = np.tanh(y / np.abs(y).max() * 5) * (1 + .35 * np.sin(2 * np.pi * 43 * t * 1.7)); y = filt(y, 280, 3800)
    y *= np.minimum(1, t * 14) * np.minimum(1, (1 - t) * 5); return mix((0, y / np.abs(y).max()), P('roar-1', .55, lo, hi=1400), mx=2.4, fo=.5)
for n, r, lo in (('trumpet-3', 1.0, .7), ('trumpet-1', .92, .62), ('trumpet-3', 1.12, .75)): add('elephant', eleph(n, r, lo), -11)
for a, r in (('breath-1', .84), ('breath-2', .8), ('gasp-2', .86), ('zombie-5', 1.35), ('gasp-1', .8)): add('man', mix(P(a, 1, r, lo=120), mx=.42), -18)
for a, r in (('zombie-4', 1.15), ('zombie-3', 1.12), ('gasp-2', .7)): add('die', mix(P(a, 1, r), P('dropLeather', .6, .8, at=.28), P('impactSoft_heavy_002', .5, .8, at=.34)), -14)
for i in (1, 2, 3): add('undead', mix(P(f'zombie-{i}', 1, .8), mx=2, fo=.4), -14)
for i, r in ((2, .74), (3, .7)): add('yaksha', mix(P(f'roar-{i}', 1, r), P('zombie-2', .4, .5), (0, body(60, 34, 1.4, 2) * .3), mx=3, fo=.8), -9)
for i in range(3): add('gear', mix(P(('chain-3', 'clothBelt', 'beltHandle2')[i], 1, .95), mx=.4), -30)
for i in (1, 3, 4, 5): add('bird', mix(P(f'bird-{i}', 1, lo=700), mx=2.6, fo=.4), -24)
for i in (1, 2, 3, 4): add('frog', mix(P(f'frog-{i}', 1, .9)), -25)
for i in (1, 2, 3): add('owl', mix(P(f'owl-{i}', 1), mx=3, fo=.5), -26)
add('monkey', mix(P('monkey-1', 1), mx=3.2, fo=.8), -26)
add('crow', mix(P('crow-1', 1), P('crow-1', .8, .95, at=.7)), -25)
add('cow', mix(P('cow-1', 1, .88)), -22); add('cow', mix(P('cow-1', 1, .8)), -23)
for i in (1, 2, 3): add('dog', mix(*[P(f'dog-{i}', 1 - j * .15, .92, at=j * (.38 + .1 * i)) for j in range(3)]), -26)
for i in (1, 2, 3): add('smith', mix(P(f'clang-{(i % 3) + 1}', .5, 1.6, lo=500), P(f'impactMetal_heavy_00{i}', 1, 1.05), mx=.9, fo=.4), -25)
for i in (1, 2, 5): add('chop', mix(P(f'wood_chop-{i}', 1, .9), mx=.6), -24)
add('drip', mix(P('bubbles-3', .4, 1.6), P('bubbles-5', .8, 1.9)), -23); add('drip', mix(P('bubbles-3', 1, 2.2)), -24); add('drip', mix(P('bubbles-2', 1, 1.7, a=0, b=.3)), -25)
add('thunder', mix(P('thunder-1', 1, .8, hi=1200)), -20)
add('door', mix(P('doorOpen_2', 1, .85)), -18); add('page', mix(P('bookFlip1', 1)), -22); add('splash', mix(P('splash-3', 1, .85)), -16); add('equip', mix(P('beltHandle1', .7), P('drawKnife2', .6, at=.12), P('clothBelt2', .6)), -18)

# ---------- บรรยากาศ (วนไร้รอยต่อ สเตอริโอ) ----------
AMB = {}
def bed(k, L, d, db, lo=80, hi=None, r=1):
    """สองข้างใช้คนละช่วงของต้นฉบับ แล้วไขว้หัวท้ายให้วนได้"""
    ch = []
    for off in (0, .47):
        y = np.zeros(int((d + 2) * SR))
        for n, g in L:
            x = filt(pitch(load(n), r), lo, hi)
            x = x[int(.1 * SR):-int(.1 * SR)]
            w = int(min(1.0, len(x) / SR * .2) * SR)              # ต่อชิ้นสั้นให้ยาวพอ
            f = np.sqrt(np.linspace(0, 1, w))
            z = np.roll(x, -int(off * len(x)))
            j = len(x) - int(off * len(x)) if off else 0
            if j and j > w and len(x) - j > w: z[j - w:j] = z[j - w:j] * f[::-1] + 0; z[j:j + w] = z[j:j + w] * f
            s = z.copy()
            while len(s) < len(y) + w: s = np.r_[s[:-w], s[-w:] * f[::-1] + z[:w] * f, z[w:]]
            y += s[:len(y)] / np.sqrt((x ** 2).mean()) * g
        n, w = int(d * SR), int(1.8 * SR)
        f = np.sqrt(np.linspace(0, 1, w)); y[:w] = y[:w] * f + y[n:n + w] * f[::-1]
        ch.append(np.r_[y[:n], y[:int(.12 * SR)]])
    s = np.stack(ch); s *= 10 ** (db / 20) / np.sqrt((s ** 2).mean()); AMB[k] = (np.tanh(s * 1.3) / 1.3, d)
bed('birds', [('forest-1', .8), ('forest-5', 1), ('forest-2', .5)], 14, -27, 500)
bed('jungle', [('forest-3', 1), ('forest-5', .7), ('crickets-2', .25)], 14, -27, 350)
bed('night', [('crickets-2', 1), ('crickets-1', .6), ('crickets-4', .35)], 13, -28, 900)
bed('crowd', [('crowd-1', 1)], 13, -27, 160, 3600)
bed('river', [('water_flow-3', .8), ('water_flow-2', 1)], 7, -27, 160, 5200, .9)
bed('waves', [('ocean_wave-1', 1), ('ocean_wave-4', 1), ('ocean_wave-3', .6)], 9, -27, 120, 3800, .8)
bed('wind', [('wind-4', 1), ('wind-1', .7)], 13, -28, 90, 1800)
bed('cave', [('wind-4', 1), ('wind-3', .5)], 11, -27, 50, 420, .6)
bed('fire', [('campfire-2', 1), ('campfire-3', .8)], 6, -24, 120)
bed('drips', [('drip-1', 1), ('drip-2', .7)], 9, -31, 300)

# ---------- เครื่องดนตรี ----------
MUS = {}
NN = {n: i for i, n in enumerate(('C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B'))}
def inst(k, f, notes, d, db, lo=None, hi=None, shape=None):
    s = open(DL + f'i_{f}.js').read()
    for n in notes:
        b = base64.b64decode(re.search(r'"' + n + r'":\s*"data:audio/ogg;base64,([^"]+)"', s).group(1))
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=b, capture_output=True).stdout, np.float32).astype(float)
        x = filt(trim(x, .004), lo, hi)
        x = x[:int(d * SR)]
        if shape: x = shape(x)
        m = min(len(x), int(.12 * SR)); x[-m:] *= np.linspace(1, 0, m)
        hz = 440 * 2 ** ((NN[n[:-1]] + 12 * (int(n[-1]) + 1) - 69) / 12)
        MUS.setdefault(k, []).append((hz, loud(x, db)))
inst('ranat', 'xylophone', ['G4', 'D5', 'A5', 'E6'], .8, -17)
inst('thum', 'marimba', ['G3', 'D4', 'A4', 'E5'], 1.4, -16)
inst('wong', 'vibraphone', ['G3', 'D4', 'A4', 'E5'], 2.2, -18, shape=lambda x: x * np.exp(-tt(3)[:len(x)] * 1.6))
inst('pi', 'shanai', ['G4', 'C5', 'F5', 'A5'], 2.6, -20, 300, 5200)
inst('khlui', 'flute', ['G4', 'D5', 'A5'], 2.8, -19)
inst('shaku', 'shakuhachi', ['D4', 'A4', 'D5'], 2.8, -18)
inst('chakhe', 'koto', ['G3', 'D4', 'A4', 'E5'], 2.0, -17)
inst('khim', 'dulcimer', ['G4', 'D5', 'A5'], 1.8, -18)
inst('shami', 'shamisen', ['A3', 'E4', 'A4'], 1.4, -18)
inst('strings', 'string_ensemble_1', ['G2', 'D3', 'A3', 'E4'], 2.9, -20)
inst('cello', 'cello', ['D2', 'A2', 'E3'], 2.8, -19)
inst('horn', 'french_horn', ['G2', 'D3', 'A3'], 2.6, -19)
inst('ooh', 'voice_oohs', ['G3', 'D4'], 2.9, -21)
inst('taiko', 'taiko_drum', ['C3', 'G3'], 1.8, -10)
inst('tom', 'melodic_tom', ['A2', 'E3', 'C4'], 1.1, -13)
inst('timp', 'timpani', ['G2'], 2.0, -13)
for k, hs in (('taiko', (56., 76.)), ('tom', (110., 136., 172.)), ('timp', (148.,))): MUS[k] = [(h, x) for h, (_, x) in zip(hs, MUS[k])]   # ระดับเสียงที่วัดได้จริง
inst('swell', 'reverse_cymbal', ['C4'], 2.6, -20)
def bell(P_, d, fs=1):
    t = tt(d); return sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t * k) for i, (f, a, k) in enumerate(P_))
def gong(f, d):                                                   # ฆ้องโหม่งมีปุ่ม: เสียงหลักสองตัวตีกันเป็นคลื่น หัวเสียงนุ่ม
    y = bell([(f, 1, .75), (f * 1.006, .7, .8), (f * 2.01, .42, 1.3), (f * 2.76, .16, 2.4), (f * 3.02, .14, 2.8), (f * 4.2, .07, 4.5), (f * 5.4, .05, 6)], d); t = tt(d)
    n = filt(R.randn(len(t)), 180, 900) * np.exp(-t * 30) * .5; return (y + n) * np.minimum(1, t / .006)
MUS['mong'] = [(f, loud(gong(f, 4.2), -13)) for f in (98., 147.)]
def ching(op):
    B = [(2790, 1, 2.6), (2806, .9, 2.8), (5460, .5, 4), (7720, .3, 6), (8990, .18, 8), (11200, .1, 11)]
    y = bell([(f, a, k if op else k + 34) for f, a, k in B], 1.5 if op else .16); return y + filt(R.randn(len(y)), 5000) * np.exp(-tt(len(y) / SR + .01)[:len(y)] * 260) * .5
MUS['ching'] = [(1000., loud(ching(True), -22))]; MUS['chap'] = [(1000., loud(ching(False), -20))]
MUS['krap'] = [(1000., loud(mix(P('impactWood_light_003', 1, 1.5)), -19))]

# ---------- เข้ารหัส ----------
def pack(name, L, ch, br):
    y, idx, p = [], [], 0
    for x in L:
        x = np.atleast_2d(x); idx.append((round(p / SR, 4), round(x.shape[1] / SR, 4))); y += [x, np.zeros((ch, int(.09 * SR)))]; p += x.shape[1] + int(.09 * SR)
    a = np.concatenate(y, 1).T.astype(np.float32)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libopus', '-b:a', br, '-application', 'audio', f'{OUT}/{name}.ogg'], input=a.tobytes(), check=True)
    print(name, round(p / SR, 1), 's', os.path.getsize(f'{OUT}/{name}.ogg') // 1024, 'KB'); return idx
D = {}
ks = [(k, x) for k, v in FX.items() for x in v]; ix = pack('snd_fx', [x for _, x in ks], 1, '64k'); D['fx'] = {}
for (k, _), i in zip(ks, ix): D['fx'].setdefault(k, []).append(i)
ix = pack('snd_amb', [v[0] for v in AMB.values()], 2, '72k'); D['amb'] = {k: (i[0], v[1]) for (k, v), i in zip(AMB.items(), ix)}
ks = [(k, h, x) for k, v in MUS.items() for h, x in v]; ix = pack('snd_mus', [x for _, _, x in ks], 1, '64k'); D['mus'] = {}
for (k, h, _), i in zip(ks, ix): D['mus'].setdefault(k, []).append((round(h, 2), *i))
open(JS, 'w').write('// สร้างจาก build_sound.py: ตำแหน่งเสียงแต่ละชิ้นในไฟล์รวม [เริ่ม, ยาว] วินาที\nexport default ' + json.dumps(D, separators=(',', ':')) + ';\n')
