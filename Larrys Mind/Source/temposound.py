"""Sounds for the drivable Tempo, synthesized from scratch (no recordings).

Run from Source with `python -I temposound.py`. Needs NumPy and FFmpeg with
Vorbis. Writes mod/sounds/tempo*.ogg: the engine loop (the game bends its
pitch with speed), the horn, a crash, a body thump, the splat, the door, a
hit on the bodywork and the fire crackle of a wreck.
"""
from pathlib import Path
import numpy as np, os, subprocess, tempfile, wave

os.chdir(Path(__file__).resolve().parent)
SR = 22050
rng = np.random.default_rng(1990)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def lowpass(x, cut):
    a = np.exp(-2 * np.pi * cut / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc = (1 - a) * v + a * acc
        y[i] = acc
    return y


def env(n, attack, release):
    e = np.ones(n)
    a, r = int(SR * attack), int(SR * release)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r) ** 2
    return e


def write(name, x, peak=0.9):
    x = x / max(1e-9, np.abs(x).max()) * peak
    data = (x * 32767).astype('<i2').tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'a.wav'
        with wave.open(str(wav), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav), '-c:a', 'libvorbis', '-q:a', '4',
                        str(Path('mod/sounds') / (name + '.ogg'))], check=True)


# Engine: a four-cylinder idle, 1 s loop with a whole number of firing cycles.
tt = t(1.0)
f0 = 48.0
phase = (tt * f0) % 1.0
pulse = np.exp(-phase * 9.0)
rumble = sum(np.sin(2 * np.pi * f0 * k * tt + k) / k ** 0.8 for k in range(1, 9))
grit = lowpass(rng.standard_normal(len(tt)), 900) * pulse
engine = 0.6 * rumble * (0.55 + 0.45 * pulse) + 1.6 * grit + 0.25 * np.sin(2 * np.pi * 24 * tt)
engine = lowpass(engine, 1400)
fade = int(SR * 0.02)       # crossfade the seam so the loop never clicks
engine[:fade] = engine[:fade] * np.linspace(0, 1, fade) + engine[-fade:] * np.linspace(1, 0, fade)
write('tempoeng', engine[:-fade], 0.8)

# Horn: two detuned, slightly clipped tones, like a 1990 sedan.
tt = t(0.5)
horn = np.tanh(2.4 * (np.sin(2 * np.pi * 415 * tt) + 0.8 * np.sin(2 * np.pi * 498 * tt)))
horn = lowpass(horn, 2600) * env(len(tt), 0.01, 0.06)
write('tempohrn', horn)

# Crash: crumpling sheet metal, a bass hit and glass.
tt = t(1.1)
metal = sum(np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) * np.exp(-tt * d)
            for f, d in [(312, 5), (547, 7), (803, 6), (1190, 9), (1733, 11), (2410, 13)])
crunch = lowpass(rng.standard_normal(len(tt)), 2200) * np.exp(-tt * 6)
bass = np.sin(2 * np.pi * 58 * tt) * np.exp(-tt * 9)
glass = np.zeros(len(tt))
for _ in range(40):
    at = int(rng.uniform(0.05, 0.7) * SR)
    n = int(0.03 * SR)
    seg = glass[at:at + n]
    seg += np.sin(2 * np.pi * rng.uniform(3000, 6500) * t(0.03)[:len(seg)]) * np.exp(-t(0.03)[:len(seg)] * 160) * rng.uniform(.2, .6)
write('tempocrs', 0.7 * metal + 1.3 * crunch + 1.4 * bass + 0.5 * glass)

# Thump: a body or a post off the bumper.
tt = t(0.28)
thump = np.sin(2 * np.pi * 72 * tt * (1 - 0.4 * tt)) * np.exp(-tt * 18) + 0.4 * lowpass(rng.standard_normal(len(tt)), 700) * np.exp(-tt * 30)
write('tempothm', thump)

# Splat: wet impact, a low thud with a falling burst of filtered noise.
tt = t(0.42)
wet = lowpass(rng.standard_normal(len(tt)), 1800) * np.exp(-tt * 11)
wet2 = lowpass(rng.standard_normal(len(tt)), 500) * np.exp(-tt * 6)
splat = 1.2 * wet + 1.0 * wet2 + 0.9 * np.sin(2 * np.pi * 64 * tt) * np.exp(-tt * 14)
write('tempospl', splat)

# Door: latch click, then the thunk of the door closing.
tt = t(0.4)
door = np.zeros(len(tt))
click = np.sin(2 * np.pi * 2300 * t(0.02)) * np.exp(-t(0.02) * 300)
door[:len(click)] += click * 0.5
k = int(0.07 * SR)
tk = tt[:len(tt) - k]
door[k:] += np.sin(2 * np.pi * 95 * tk) * np.exp(-tk * 16) + 0.5 * lowpass(rng.standard_normal(len(tk)), 800) * np.exp(-tk * 25)
write('tempodor', door, 0.7)

# Hit: something smacked into the bodywork.
tt = t(0.32)
clang = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in [(420, 14), (690, 18), (1310, 22)])
clang += 0.6 * lowpass(rng.standard_normal(len(tt)), 3000) * np.exp(-tt * 40)
write('tempohit', clang, 0.7)

# Fire: a crackling loop for the wreck.
tt = t(1.5)
roar = lowpass(rng.standard_normal(len(tt)), 260)
pops = np.zeros(len(tt))
for _ in range(60):
    at = int(rng.uniform(0, 1.45) * SR)
    n = int(0.012 * SR)
    pops[at:at + n] += rng.standard_normal(n) * np.exp(-np.arange(n) / (0.002 * SR)) * rng.uniform(.3, 1)
fire = 1.6 * roar + 0.5 * pops
fade = int(SR * 0.05)
fire[:fade] = fire[:fade] * np.linspace(0, 1, fade) + fire[-fade:] * np.linspace(1, 0, fade)
write('tempofir', fire[:-fade], 0.6)
print('Tempo sounds written to mod/sounds')
