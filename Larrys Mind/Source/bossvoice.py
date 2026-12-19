"""The Superintendent's finale lines, voiced with the open Kokoro TTS model (Apache 2.0).

Needs `pip install kokoro-onnx soundfile` and the two model files from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
(kokoro-v1.0.onnx and voices-v1.0.bin) in the folder named by KOKORO_DIR, or next to this file.
The voice is am_onyx pitched down a little so he sounds bigger than the Shift Leads.
Writes boss0-4.wav here and the game's mod/sounds/boss0-4.ogg (needs FFmpeg with Vorbis).
The captions and their lengths live in ShiftRadio.BossLine in mod/ZSCRIPT; this script
prints the tic counts to put there when a line changes.
"""
from pathlib import Path
import os, subprocess
import kokoro_onnx, soundfile

os.chdir(Path(__file__).parent)
models = Path(os.environ.get('KOKORO_DIR', '.'))
tts = kokoro_onnx.Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
LINES = [
    ("You're late. Punch in.", 0.9),                     # he spots you
    ('All hands on deck!', 0.95),                        # jumps on the wheel, calls the Shift Leads
    ('I can see the whole floor from up here!', 1.0),    # riding the wheel
    ("That's it. You're fired!", 0.92),                  # the wheel jams, he drops back down
    ("This... isn't... efficient...", 0.72),             # last words
]
for n, (text, speed) in enumerate(LINES):
    audio, rate = tts.create(text, voice='am_onyx', speed=speed, lang='en-us')
    soundfile.write(f'boss{n}.wav', audio, rate)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'boss{n}.wav', '-af',
                    f'asetrate={rate}*0.92,aresample=22050,atempo=1.0869,highpass=f=70,'
                    'acompressor=threshold=0.06:ratio=4:makeup=3,volume=2.2,'
                    'asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96',
                    '-ac', '1', '-c:a', 'libvorbis', '-q:a', '3', f'mod/sounds/boss{n}.ogg'], check=True)
    seconds = len(audio) / rate
    print(f'boss{n}', round(seconds, 2), 's', round(seconds * 35) + 14, 'tics')
