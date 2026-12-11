# "Pip the Acorn" soundtrack: an original 3/4 lullaby in F major (72 bpm, one bar = 2.5 s) and story SFX, synthesized
# with the claude-animated-shorts DSP kit and instruments (numpy/scipy). Mixed under the narration: music ducked while
# Pip's story is told, master at -16 LUFS integrated, true peak <= -1.5 dBTP. Writes mix.wav (48 kHz stereo 24-bit).
import sys, os, json
SKILL = "/home/user/mromidev/claude-animated-shorts/templates/audio"
sys.path.insert(0, SKILL)
import numpy as np
from scipy import signal
from dsp import (SR, ns, tt, rng, lp, hp, bp, pan, st, place, widen, make_ir, convolve_st, integrated, true_peak,
                 dbg, read_wav, write_wav, fades, colored, smooth_noise, modal)
import instruments as I
import sfx_gen as X

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "..", "voice", "timeline.json")))
DUR = 1677 / 30
N = ns(DUR)
BAR, BEAT = 2.5, 2.5 / 3
from types import SimpleNamespace
W = SimpleNamespace(named=4.3, whoosh=8.35, letGo=8.95, land=10.9, rolled=13.6, snuggled=15.1, ground=16.6, snow=20.2, slept=22.9,
         rain=26.7, woke=28.7, stretched=29.6, root=31.6, sprout=34.0, hello=36.3, grew=40.2, strong=44.4, acorns=46.6,
         goodnightPip=49.75, goodnightAcorns=51.0, sleepTight=52.6)
m2f = I.m2f

# ---------------------------------------------------------------- music
F_, C_, Bb, Dm, Gm, Am = [53, 57, 60], [48, 52, 55], [46, 50, 53], [50, 53, 57], [43, 50, 55], [45, 52, 57]
THEME = [  # (bar-in-phrase, beat, beats, midi)  original melody, music-box register
    (0, 0, 2, 72), (0, 2, 1, 69), (1, 0, 1, 70), (1, 1, 1, 69), (1, 2, 1, 67), (2, 0, 2, 69), (2, 2, 1, 65), (3, 0, 3, 67),
    (4, 0, 2, 72), (4, 2, 1, 74), (5, 0, 1, 72), (5, 1, 1, 69), (5, 2, 1, 65), (6, 0, 1, 67), (6, 1, 1, 69), (6, 2, 1, 67),
    (7, 0, 3, 65)]
THEME_CH = [F_, C_, F_, C_, Bb, F_, C_, F_]
WINTER = [(0, 0, 3, 69), (1, 0, 2, 65), (1, 2, 1, 67), (2, 0, 3, 62), (3, 0, 3, 64)]   # slow, sparse, Dm colour
WINTER_CH = [Dm, Bb, Gm, C_]
# phrase starts (s): autumn theme from the downbeat, winter under the snow, theme again in spring + growth, coda at night
PLAN = [("theme", 0.0, "box"), ("winter", 20.0, "box"), ("theme", 30.0, "glock"), ("grow", 40.0, "glock"), ("coda", 50.0, "box")]

mus = np.zeros((2, N)); r = rng(7)
def note(inst, t, midi, beats, vel, p=0.0):
    f = m2f(midi)
    if inst == "box":
        y = I.musicbox(f, vel, r, dur=max(1.4, beats * BEAT + 0.8))
    elif inst == "glock":
        y = 0.6 * I.glock(f, vel * 0.8, r, dur=1.8) + 0.7 * I.musicbox(f, vel * 0.7, r, dur=1.8)
    else:
        y = I.vibes(f, vel, r, dur=beats * BEAT + 1.0)
    place(mus, pan(y, p), t, 1.0)

def chord_bar(t, ch, vel=0.32, bass=True, bars=1, warm=900):
    place(mus, I.pad([m2f(m) for m in ch], bars * BAR, vel, r, att=0.7, rel=1.2, warm=warm), t, 1.0)
    if bass:  # soft pizzicato root on beat 1, fifth on beat 3
        place(mus, pan(I.pluck(m2f(ch[0] - 12), 0.55, r, dur=1.2, bright=0.25), -0.2), t)
        place(mus, pan(I.pluck(m2f(ch[0] - 5), 0.35, r, dur=1.0, bright=0.25), -0.2), t + 2 * BEAT)

def theme(t0, inst, vel=0.55, bars=8):
    for b in range(bars):
        chord_bar(t0 + b * BAR, THEME_CH[b])
    for (b, bt, ln, m) in THEME:
        if b < bars:
            note(inst, t0 + b * BAR + bt * BEAT, m, ln, vel, 0.15)
            if inst == "glock" and ln >= 2:   # spring: a sparkle a sixth below on long notes
                note("box", t0 + b * BAR + bt * BEAT + 0.02, m - 9, ln, vel * 0.35, -0.3)

for kind, t0, inst in PLAN:
    if kind == "theme":
        theme(t0, inst)
    elif kind == "winter":
        for b, ch in enumerate(WINTER_CH):
            chord_bar(t0 + b * BAR, ch, vel=0.26, bass=False, warm=650)
        for (b, bt, ln, m) in WINTER:
            note("vibes", t0 + b * BAR + bt * BEAT, m, ln, 0.4, 0.1)
    elif kind == "grow":  # "grew, and grew, and grew": rising arpeggios over F - Bb - C - F, the big tree on "strong"
        for b, ch in enumerate([F_, Bb, C_, F_]):
            chord_bar(t0 + b * BAR, ch, vel=0.34 + 0.03 * b)
            for k in range(6):
                note("glock", t0 + b * BAR + k * BEAT / 2, ch[k % 3] + 12 + 12 * (k // 3) + (b == 3) * 0, 0.5, 0.32 + 0.04 * b, -0.4 + 0.16 * k)
    elif kind == "coda":  # night: music box alone, last phrase of the theme, slowing to the final F
        chord_bar(t0, F_, vel=0.22, bass=False, bars=2, warm=600)
        tm = t0 + 0.4
        for i, (m, ln) in enumerate([(72, 2), (69, 1), (67, 1.2), (69, 1.5), (65, 4)]):
            note("box", tm, m, ln, 0.42 - 0.03 * i, 0.1); tm += ln * BEAT * (1 + 0.12 * i)
        place(mus, I.pad([m2f(m) for m in [41, 53, 57, 60]], 4.0, 0.2, r, att=1.0, rel=2.0, warm=600), t0 + 2 * BAR)

mus = fades(mus, 0.5, 2.5)

# ---------------------------------------------------------------- SFX
sfx = np.zeros((2, N)); rs = rng(11)
def S(x, t, g=1.0, p=0.0):
    place(sfx, pan(x, p) if np.ndim(x) == 1 else x, t, g)

# autumn: soft breeze + leaves under shots 1-3, the gust on "whoosh!"
S(X.breeze(19.0, rs, level=0.5, gust=0.25, bright=600), 0.0, 0.05)
S(widen(X.whoosh(1.6, rs, peak=0.55, f_lo=300, f_hi=1800, tail=0.5), rs), W.whoosh - 0.4, 0.35)
S(X.breeze(2.5, rs, level=1.0, gust=0.6, bright=1200), W.whoosh - 0.2, 0.18)
# let go: a tiny wooden "tik" (stem snap)
S(modal(0.08, [(2600, 1.0, 0.012), (4100, 0.5, 0.006)], rs), W.letGo, 0.35, -0.2)
# falling: descending slide whistle-ish sine, very soft
tf = tt(W.land - W.letGo); f = 1400 * (1 - 0.55 * (tf / tf[-1]) ** 1.3)
S(np.sin(np.cumsum(2 * np.pi * f / SR)) * np.sin(np.pi * tf / tf[-1]) ** 0.7, W.letGo + 0.05, 0.05)
# landing: soft "boink" + two smaller bounces, then a little rolling rustle
def boink(g):
    return modal(0.35, [(180, 1.0, 0.09), (420, 0.4, 0.05), (900, 0.15, 0.02)], rs) * g
S(boink(1.0), W.land, 0.42); S(boink(0.6), W.land + 0.3, 0.3); S(boink(0.35), W.land + 0.45, 0.25)
roll = bp(colored(ns(W.snuggled - W.land - 0.6), rs, 0.5), 600, 3000) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.2 * tt(W.snuggled - W.land - 0.6))))
S(fades(roll, 0.2, 0.4), W.land + 0.5, 0.03)
# snuggle into the ground: soft earth settle
S(fades(lp(colored(ns(0.6), rs, 1.0), 500) * np.exp(-tt(0.6) / 0.2), 0.01, 0.1), W.snuggled, 0.12)
# winter: hushed wind
S(X.breeze(11.0, rs, level=0.8, gust=0.12, bright=450), 18.6, 0.06)
# spring rain "pitter, patter": droplets
rain = np.zeros(ns(6.0)); tm = 0.0
while tm < 5.8:
    d = modal(0.05, [(rs.uniform(1800, 4200), 1.0, 0.006)], rs) * rs.uniform(0.3, 1.0)
    i = ns(tm); rain[i:i + len(d)] += d[: len(rain) - i]; tm += rs.exponential(0.05)
rain = rain * np.clip(np.minimum(tt(6.0) / 0.8, (6.0 - tt(6.0)) / 1.5), 0, 1)
S(widen(rain, rs), 25.2, 0.12)
S(X.breeze(6.0, rs, level=0.6, gust=0.3, bright=1500), 25.2, 0.025)
# stretch: a little rising "bloop"
ts = tt(0.5); S(np.sin(np.cumsum(2 * np.pi * (500 + 700 * ts / 0.5) / SR)) * np.sin(np.pi * ts / 0.5), W.stretched, 0.06)
# root wiggle: squiggly low creak; sprout pops: a cork "pop" + sparkle
S(X.creak(0.9, rs, rate0=40, rate1=90, scale=0.6) if hasattr(X, "creak") else np.zeros(1), W.root, 0.06)
S(modal(0.12, [(700, 1.0, 0.02), (1500, 0.3, 0.01)], rs), W.sprout + 0.3, 0.3)
for k, m in enumerate([84, 88, 91, 96]):
    S(I.glock(m2f(m), 0.5, rs, dur=1.2), W.sprout + 0.35 + 0.07 * k, 0.12, -0.3 + 0.2 * k)
# daytime birds while the sprout greets the sun and the tree grows
S(X.bird_chirps(14.0, rs, density=0.35, kind="sparrow"), 33.0, 0.025, 0.5)
S(X.bird_chirps(10.0, rs, density=0.3, kind="blackbird"), 37.0, 0.02, -0.5)
# full-size oak on "strong": shimmer
for k, m in enumerate([77, 81, 84, 89, 93, 96]):
    S(I.glock(m2f(m), 0.5, rs, dur=1.5), W.strong - 0.2 + 0.06 * k, 0.11, -0.5 + 0.2 * k)
# night: crickets
cr = X.crickets(DUR - 48.6, rs, voices=3)
S(widen(cr * np.clip(tt(DUR - 48.6) / 1.5, 0, 1), rs), 48.6, 0.012)

# ---------------------------------------------------------------- mix
v, vsr = read_wav(os.path.join(HERE, "..", "voice", "voice.wav"))
v = v.mean(0) if v.ndim == 2 else v
v = signal.resample_poly(v, SR, vsr)[:N]
voice = np.zeros((2, N)); place(voice, st(v), 0.0)
# light warm room on the voice and a lullaby hall on the music
ir = make_ir(1.6, 3, hf=1.4)
mus = 0.82 * mus + 0.3 * convolve_st(mus, ir)
voice = voice + 0.06 * convolve_st(voice, make_ir(0.5, 5))
# duck music + sfx beds while the narrator speaks (key from timeline.json)
key = np.zeros(N)
for k, ab in TL.items():
    if k.startswith("L"):
        a, b = ab; key[ns(a - 0.15): ns(b + 0.2)] = 1
key = signal.filtfilt(*signal.butter(1, 2.0, fs=SR), key)
duck = dbg(-5.0 * key)
vl = integrated(voice)
mus *= dbg(vl - 10.0 - integrated(mus)) * duck
sfx *= dbg(-9.0) * np.sqrt(duck)
mix = voice + mus + sfx
mix *= dbg(-16.0 - integrated(mix))
tp = true_peak(mix)
if tp > -1.5:   # gentle soft-clip only on the rare overs
    g = dbg(-1.5 - tp); mix = np.tanh(mix / dbg(-1.5) * 1.0) * dbg(-1.5) if tp > 0 else mix * g
mix = fades(mix, 0.01, 1.2)
write_wav(os.path.join(HERE, "..", "public", "mix.wav"), mix)
write_wav(os.path.join(HERE, "stem_music.wav"), mus); write_wav(os.path.join(HERE, "stem_sfx.wav"), sfx)
print("mix LUFS %.1f  TP %.1f dBTP  voice %.1f  music %.1f  sfx %.1f  dur %.3f" % (integrated(mix), true_peak(mix), integrated(voice), integrated(mus), integrated(sfx), mix.shape[1] / SR))
