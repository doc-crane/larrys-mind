"""Vibe Girl's three lines, voiced with the open Kokoro TTS model (Apache 2.0).

Needs `pip install kokoro-onnx soundfile` and the two model files from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
(kokoro-v1.0.onnx and voices-v1.0.bin) in the folder named by KOKORO_DIR, or next to this file.
The lines are given as phonemes so the vowels come out Minnesota: a flat, held "o" in
"though" and "yo" instead of the gliding "oh", and a broad "ah" in "what".
Writes vibe0-2.wav here and the game's mod/sounds/vibe0-2.ogg (needs FFmpeg with Vorbis).
"""
from pathlib import Path
import os, subprocess
import kokoro_onnx, soundfile

os.chdir(Path(__file__).parent)
models = Path(os.environ.get('KOKORO_DIR', '.'))
tts = kokoro_onnx.Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
LINES = [
    # What's up though?
    ('wˌɑts ˈʌp ðˈoːː?', 0.86),
    # Pechugas!
    ('pɛtʃˈuːɡɑs!', 0.92),
    # Yo, what the fuck are you doin'?
    ('jˈoːː, wˌɑt ðə fˈʌk ɑːɹ juː dˈuːɪn?', 0.95),
]
for n, (phonemes, speed) in enumerate(LINES):
    audio, rate = tts.create(phonemes, voice='af_bella', speed=speed, is_phonemes=True)
    soundfile.write(f'vibe{n}.wav', audio, rate)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'vibe{n}.wav', '-af',
                    'aresample=22050,highpass=f=90,acompressor=threshold=0.06:ratio=4:makeup=3,'
                    'volume=2,asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96',
                    '-ac', '1', '-c:a', 'libvorbis', '-q:a', '3', f'mod/sounds/vibe{n}.ogg'], check=True)
    print(f'vibe{n}', round(len(audio) / rate, 2), 's')
