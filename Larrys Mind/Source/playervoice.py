"""Voices every line in PlayerLines.txt for the player, with the open Kokoro TTS model (Apache 2.0).

Runs anywhere, unlike PlayerVoice.ps1 (Windows only, Microsoft Mark). Using one voice for every
line keeps the main character sounding like one person.
Needs `pip install kokoro-onnx soundfile` and the two model files from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
(kokoro-v1.0.onnx and voices-v1.0.bin) in the folder named by KOKORO_DIR, or next to this file.
Writes ranger0-N.wav here and mod/sounds/ranger0-N.ogg with the same filter chain as
encode.ps1 (needs FFmpeg with Vorbis). Rebuild with build.py afterwards.
"""
from pathlib import Path
import os, subprocess
import kokoro_onnx, soundfile

os.chdir(Path(__file__).parent)
models = Path(os.environ.get('KOKORO_DIR', '.'))
tts = kokoro_onnx.Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
VOICE, SPEED = 'am_michael', 0.94
lines = [l.strip() for l in Path('PlayerLines.txt').read_text(encoding='utf-8-sig').splitlines() if l.strip()]
for n, line in enumerate(lines):
    audio, rate = tts.create(line, voice=VOICE, speed=SPEED, lang='en-us')
    soundfile.write(f'ranger{n}.raw.wav', audio, rate)
    # Same 22 kHz mono 16-bit format build.py reads for the caption timing.
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'ranger{n}.raw.wav', '-ar', '22050',
                    '-ac', '1', '-c:a', 'pcm_s16le', f'ranger{n}.wav'], check=True)
    os.remove(f'ranger{n}.raw.wav')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'ranger{n}.wav', '-af',
                    'aresample=22050,asetrate=21100,aresample=44100,highpass=f=72,lowpass=f=8000,'
                    'bass=g=3:f=130,acompressor=threshold=0.07:ratio=4:makeup=3,volume=1.5,'
                    'asoftclip=type=tanh:threshold=0.88,alimiter=limit=0.93',
                    '-c:a', 'libvorbis', '-q:a', '5', f'mod/sounds/ranger{n}.ogg'], check=True)
    print(f'ranger{n}', round(len(audio) / rate, 2), 's', line)
