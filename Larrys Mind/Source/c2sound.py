"""Chapter 2 sound effects, synthesized with NumPy and encoded with FFmpeg (Vorbis).

Writes mod/sounds/c2*.ogg for the names in mod/SNDINFO's Chapter 2 block. Run it with
`python -I c2sound.py`. Every sound is made from noise, tones and envelopes, so there
are no recordings in it.
"""
from pathlib import Path
import numpy as np, os, subprocess, tempfile, wave

os.chdir(Path(__file__).parent)
R = 22050
rng = np.random.default_rng(2002)
def t(sec): return np.arange(int(R * sec)) / R
def env(n, a=0.005, d=0.1):
    x = np.arange(n) / R
    return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def noise(sec): return rng.uniform(-1, 1, int(R * sec))
def lowpass(x, k):
    k = max(1, int(k)); return np.convolve(x, np.ones(k) / k, 'same')
def tone(freqs, sec):
    f = np.interp(np.arange(int(R * sec)), np.linspace(0, int(R * sec), len(freqs)), freqs)
    return np.sin(2 * np.pi * np.cumsum(f) / R)
def mix(*parts):
    n = max(len(p) for p in parts); out = np.zeros(n)
    for p in parts: out[:len(p)] += p
    return out
def write(name, x, loop=False):
    x = x / max(1e-6, np.abs(x).max()) * 0.9
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f: path = f.name
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R)
        w.writeframes((x * 32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', path, '-c:a', 'libvorbis', '-q:a', '4',
                    f'mod/sounds/c2{name}.ogg'], check=True)
    os.unlink(path)

# Taser: a buzzing crackle at 60 Hz pulses.
s = t(0.45); buzz = np.sign(np.sin(2 * np.pi * 120 * s)) * 0.4 + noise(0.45) * (np.sin(2 * np.pi * 60 * s) > 0.6)
write('taser', buzz * env(len(s), 0.002, 0.25))
# Cart train: rattling wheels rolling up.
s = t(0.9); rattle = noise(0.9) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * s)) * np.minimum(1, s * 3)
write('cart', lowpass(rattle, 6) + 0.3 * tone([70, 90], 0.9) * np.minimum(1, s * 3))
# Business card flick.
write('flick', lowpass(noise(0.08), 2) * env(int(R * 0.08), 0.001, 0.02))
# Gull: falling, nasal squawks.
def squawk(f0, f1, sec):
    s = tone([f0, f1], sec); return (np.sign(s) * 0.5 + s) * env(len(s), 0.01, sec / 2.5)
write('gull', np.concatenate([squawk(1500, 900, 0.22), np.zeros(800), squawk(1400, 800, 0.18), np.zeros(600), squawk(1300, 700, 0.3)]))
write('falcon', squawk(3200, 2400, 0.5) + 0.4 * squawk(3400, 2600, 0.5))
# Wet splat (turkey leg landing).
write('splat', lowpass(noise(0.3), 10) * env(int(R * 0.3), 0.002, 0.07) + 0.6 * tone([180, 60], 0.3) * env(int(R * 0.3), 0.001, 0.05))
# Shield clank and mace hit: metal partials.
def clank(base, sec):
    s = t(sec); return sum(np.sin(2 * np.pi * base * k * s) / k for k in (1, 2.76, 5.4, 8.93)) * env(len(s), 0.001, sec / 4)
write('shield', clank(620, 0.6) + 0.3 * noise(0.6) * env(int(R * 0.6), 0.001, 0.02))
write('mace', mix(lowpass(noise(0.4), 20) * env(int(R * 0.4), 0.001, 0.08) * 1.5, clank(310, 0.4) * 0.6))
# Whoosh: band-limited noise sweeping past.
s = t(0.35); write('whoosh', lowpass(noise(0.35), 4) * np.sin(np.pi * s / 0.35) ** 2)
# Binder slap.
write('binder', lowpass(noise(0.18), 8) * env(int(R * 0.18), 0.001, 0.03) + tone([120, 80], 0.18) * env(int(R * 0.18), 0.001, 0.04))
# Golf ball tick.
write('golf', clank(2400, 0.12) * 0.7 + noise(0.12) * env(int(R * 0.12), 0.0005, 0.005))
# Glass shatter: many tiny bright clinks over a crash.
g = lowpass(noise(1.0), 2) * env(int(R * 1.0), 0.001, 0.15)
for _ in range(40):
    at = int(rng.uniform(0, 0.8) * R); c = clank(rng.uniform(2500, 6000), 0.15) * rng.uniform(0.1, 0.4)
    g[at:at + len(c)] += c[:len(g) - at]
write('glass', g)
# Helicopter rotor: thumping loop, exactly 1 second.
s = t(1.0); thump = (np.sin(2 * np.pi * 8 * s) > 0.7) * lowpass(noise(1.0), 30) * 2 + 0.3 * tone([55, 55], 1.0)
write('rotor', thump, loop=True)
# Horse: galloping hooves then a whinny.
h = np.zeros(int(R * 1.4))
for i in range(8):
    at = int((i * 0.11 + (0.04 if i % 2 else 0)) * R); c = lowpass(noise(0.05), 12) * env(int(R * 0.05), 0.001, 0.012)
    h[at:at + len(c)] += c
s = t(0.6); wh = tone([700, 1100, 900, 600], 0.6) * (1 + 0.5 * np.sin(2 * np.pi * 28 * s)) * env(len(s), 0.05, 0.3)
h[int(0.85 * R):int(0.85 * R) + len(wh)] += 0.5 * wh[:len(h) - int(0.85 * R)]
write('horse', h)
# Joe D's head: a huge low groan when hit, and a wet spit when he launches a cube.
s = t(1.2); write('jdpain', (tone([110, 80, 55], 1.2) + 0.5 * tone([220, 150, 100], 1.2)) * (1 + 0.4 * np.sin(2 * np.pi * 9 * s)) * env(len(s), 0.05, 0.6) + 0.2 * lowpass(noise(1.2), 40))
write('jdspit', lowpass(noise(0.45), 5) * env(int(R * 0.45), 0.003, 0.12) + 0.5 * tone([300, 120], 0.45) * env(int(R * 0.45), 0.003, 0.08))
# Nail gun: pneumatic thunk.
write('nail', mix(lowpass(noise(0.12), 3) * env(int(R * 0.12), 0.0005, 0.02), clank(900, 0.12) * 0.5, tone([150, 70], 0.12) * env(int(R * 0.12), 0.0005, 0.03)))
print('wrote', len(list(Path('mod/sounds').glob('c2*.ogg'))), 'Chapter 2 sounds')
