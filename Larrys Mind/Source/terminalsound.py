"""Synthesizes the MAP05/06 hazard sounds into mod/sounds (needs NumPy and
FFmpeg with Vorbis): the 737 engine spooling up, the forklift's reverse
beeper and horn, and the giant bong bubbling. Run: python -I terminalsound.py
"""
import os
import subprocess
import tempfile
import wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / 'mod' / 'sounds'
RATE = 22050
rng = np.random.default_rng(737)


def write(name, x):
    x = np.clip(x / max(1e-6, np.abs(x).max()) * .9, -1, 1)
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / 'a.wav'
        with wave.open(str(wav), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((x * 32767).astype('<i2').tobytes())
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(wav), '-c:a', 'libvorbis', '-q:a', '4',
                        str(OUT / (name + '.ogg'))], check=True)


def lowpass(x, a):
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += a * (v - acc)
        y[i] = acc
    return y


def jet():
    """Turbofan spooling up: rising whine over a swelling roar, ~2.3 s."""
    n = int(RATE * 2.3)
    t = np.arange(n) / RATE
    env = np.clip(t / 1.6, 0, 1) ** 1.5
    f = 900 + 2600 * env
    phase = np.cumsum(2 * np.pi * f / RATE)
    whine = np.sin(phase) * .25 + np.sin(phase * 1.5) * .1
    roar = lowpass(rng.standard_normal(n), .08) * (0.3 + 2.5 * env)
    rumble = np.sin(np.cumsum(2 * np.pi * (40 + 30 * env) / RATE)) * .4 * env
    x = whine * (.4 + .6 * env) + roar + rumble
    fade = np.minimum(1, (n - np.arange(n)) / (RATE * .25))
    return x * fade


def beep():
    n = int(RATE * .45)
    t = np.arange(n) / RATE
    on = (t < .28).astype(float)
    return np.sign(np.sin(2 * np.pi * 1180 * t)) * .5 * on * np.minimum(1, (.28 - t + 1e-3) * 200).clip(0, 1)


def horn():
    n = int(RATE * .5)
    t = np.arange(n) / RATE
    x = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (392, 494))
    return x * np.minimum(1, (n - np.arange(n)) / (RATE * .05))


def bubble():
    n = int(RATE * 1.2)
    x = np.zeros(n)
    t = np.arange(n) / RATE
    for k in range(14):
        s = int(rng.uniform(0, .95) * RATE)
        f0 = rng.uniform(180, 420)
        m = int(RATE * .12)
        tt = np.arange(m) / RATE
        b = np.sin(2 * np.pi * (f0 + 900 * tt) * tt) * np.exp(-tt * 30)
        x[s:s + m] += b[:max(0, min(m, n - s))]
    return x + lowpass(rng.standard_normal(n), .05) * .3


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    write('jetspool', jet())
    write('forkbeep', beep())
    write('forkhorn', horn())
    write('bubble', bubble())
    print('terminal sounds written')
