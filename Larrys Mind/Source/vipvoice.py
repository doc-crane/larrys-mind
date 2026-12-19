"""The VIP room chorus: "We love you, Jeff!" sung out by the dancers.

Voiced with the open Kokoro TTS model (Apache 2.0), same setup as vibevoice.py:
`pip install kokoro-onnx soundfile numpy` and the two model files from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
in the folder named by KOKORO_DIR, or next to this file.
Line 0 is three voices together, line 1 a single voice. Writes lovejeff0-1.wav
here and mod/sounds/lovejeff0-1.ogg (needs FFmpeg with Vorbis).
"""
from pathlib import Path
import os, subprocess
import numpy as np, kokoro_onnx, soundfile

os.chdir(Path(__file__).parent)
models = Path(os.environ.get('KOKORO_DIR', '.'))
tts = kokoro_onnx.Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
TEXT = 'We love you, Jeff!'
def say(voice, speed):
    audio, rate = tts.create(TEXT, voice=voice, speed=speed, lang='en-us')
    return np.asarray(audio, dtype=np.float32), rate
takes = []
for voice, speed, delay in [('af_bella', 1.0, 0.0), ('af_nicole', 0.97, 0.045), ('af_sarah', 1.03, 0.02)]:
    audio, rate = say(voice, speed)
    takes.append(np.concatenate([np.zeros(int(delay * rate), np.float32), audio]))
size = max(len(t) for t in takes)
chorus = sum(np.pad(t, (0, size - len(t))) for t in takes) / 2.2
solo, rate = say('af_bella', 0.95)
for n, audio in enumerate([chorus, solo]):
    soundfile.write(f'lovejeff{n}.wav', audio, rate)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'lovejeff{n}.wav', '-af',
                    'aresample=22050,highpass=f=90,acompressor=threshold=0.06:ratio=4:makeup=3,'
                    'volume=2,asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96',
                    '-ac', '1', '-c:a', 'libvorbis', '-q:a', '3', f'mod/sounds/lovejeff{n}.ogg'], check=True)
    print(f'lovejeff{n}', round(len(audio) / rate, 2), 's')
