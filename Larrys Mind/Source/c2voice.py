"""Chapter 2 voices, made with the open Kokoro TTS model (Apache 2.0), like vibevoice.py.

Needs `pip install kokoro-onnx soundfile` and the two model files from
https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
(kokoro-v1.0.onnx and voices-v1.0.bin) in the folder named by KOKORO_DIR, or next to this file.
Writes mod/sounds/c2*.ogg (needs FFmpeg with Vorbis) and prints the caption lengths in
tics for mod/scripts/chapter2.zs. Captions live there too; keep the two in step.
"""
from pathlib import Path
import os, subprocess, tempfile
import kokoro_onnx, soundfile

os.chdir(Path(__file__).parent)
models = Path(os.environ.get('KOKORO_DIR', '.'))
tts = kokoro_onnx.Kokoro(str(models / 'kokoro-v1.0.onnx'), str(models / 'voices-v1.0.bin'))
# name, text, voice, speed, pitch (1 = as spoken)
LINES = [
    # Crowd lines, c2/line0-14, five speakers in C2Lines order.
    ('line0', 'Sir! Sir!', 'am_eric', 1.0, 1.0),
    ('line1', 'Stop resisting!', 'am_eric', 1.0, 1.0),
    ('line2', "I'm calling it in!", 'am_eric', 1.0, 1.0),
    ('line3', 'Coming through!', 'am_puck', 1.1, 1.0),
    ('line4', 'Behind! Behind!', 'am_puck', 1.1, 1.0),
    ('line5', 'Watch your ankles!', 'am_puck', 1.05, 1.0),
    ('line6', "Let's circle back!", 'am_liam', 1.1, 1.04),
    ('line7', 'Synergy, bro!', 'am_liam', 1.0, 1.04),
    ('line8', 'Can I get your card?', 'am_liam', 1.05, 1.04),
    ('line9', 'Huzzah, asshole!', 'bf_emma', 1.0, 1.0),
    ('line10', 'Eat your fucking chicken!', 'bf_emma', 1.0, 1.0),
    ('line11', 'No forks, peasant!', 'bf_emma', 1.0, 1.0),
    ('line12', 'For the King!', 'bm_george', 0.95, 0.9),
    ('line13', 'Yield, knave!', 'bm_george', 0.95, 0.9),
    ('line14', 'Get off my horse!', 'bm_george', 1.0, 0.9),
    # District Manager
    ('dm0', "You're not on my schedule.", 'am_adam', 0.95, 0.94),
    ('dm1', "Let's talk about your attitude.", 'am_adam', 0.95, 0.94),
    ('dm2', 'Clock out. Permanently.', 'am_adam', 0.85, 0.94),
    # The Red Knight
    ('rk0', 'For Regional!', 'bm_lewis', 0.95, 0.88),
    ('rk1', 'The crowd loves me!', 'bm_lewis', 1.0, 0.88),
    ('rk2', 'Yield!', 'bm_lewis', 0.9, 0.88),
    # Regional
    ('rg0', "Let's take this offline.", 'am_fenrir', 0.9, 0.9),
    ('rg1', "You're being let go.", 'am_fenrir', 0.85, 0.9),
    ('rg2', 'I flew in for this?', 'am_fenrir', 0.9, 0.9),
    ('rg3', 'Corporate will hear about this.', 'am_fenrir', 0.8, 0.88),
    # Joe D, Jeff's lines. Older, gravelly.
    ('jd0', 'I work for a fucking clown, Tone.', 'am_echo', 0.92, 0.86),
    ('jd1', 'What the fuck is the matter with you?', 'am_echo', 1.0, 0.86),
    ('jd2', 'This cocksucker.', 'am_echo', 0.9, 0.86),
]
for name, text, voice, speed, pitch in LINES:
    audio, rate = tts.create(text, voice=voice, speed=speed, lang='en-us' if voice[0] == 'a' else 'en-gb')
    with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
        wav = f.name
    soundfile.write(wav, audio, rate)
    shift = f'asetrate={rate}*{pitch},aresample=22050,atempo={1/pitch:.4f},' if pitch != 1.0 else 'aresample=22050,'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', wav, '-af',
                    shift + 'highpass=f=80,acompressor=threshold=0.06:ratio=4:makeup=3,volume=2,'
                    'asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96',
                    '-ac', '1', '-c:a', 'libvorbis', '-q:a', '3', f'mod/sounds/c2{name}.ogg'], check=True)
    os.unlink(wav)
    seconds = len(audio) / rate
    print(name, round(seconds, 2), 's', round(seconds * 35) + 14, 'tics')
