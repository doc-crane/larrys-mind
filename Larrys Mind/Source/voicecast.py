"""Render the additional cast locally. Requires kokoro-onnx, soundfile, imageio-ffmpeg.
Set KOKORO_DIR as in c2voice.py. Does not need to run for normal game builds.
The existing player, Vibe Girl, finale and Chapter 2 dialogue takes are preserved.
"""
from pathlib import Path
import os
import subprocess
import tempfile
import json

import kokoro_onnx
import soundfile as sf
import onnxruntime as rt
from imageio_ffmpeg import get_ffmpeg_exe

ROOT = Path(__file__).resolve().parent
SOUNDS = ROOT/'mod/sounds'

# One voice per role. Different appearances of the same person keep their voice.
# Role, performer, speed, pitch and short contact sounds.
CAST = {
    'ranger': ('am_michael', .94, .957, 'Oof!', 'Aah!'),
    'lead': ('bm_daniel', 1.03, 1.04, 'Ow!', 'Oh, shit!'),
    'smoke': ('am_santa', .91, 1.06, 'Whoa!', 'Oh, man!'),
    'racer': ('bm_fable', 1.14, 1.1, 'Hey!', 'My legs!'),
    'wine': ('af_kore', .96, 1.02, 'Ugh!', 'Damn it!'),
    'vibe': ('af_bella', .91, 1., 'Ow!', 'Oh, fuck!'),
    'supt': ('am_onyx', .94, .92, 'Hmph!', 'Gah!'),
    'cop': ('am_eric', 1., 1., 'Ow!', 'Officer down!'),
    'cart': ('am_puck', 1.1, 1., 'Oof!', 'My cart!'),
    'bro': ('am_liam', 1.08, 1.04, 'Bro!', 'Oh, God!'),
    'wench': ('bf_emma', 1., 1., 'Oi!', 'Bastard!'),
    'knight': ('bm_george', .95, .90, 'Gah!', 'I yield!'),
    'dm': ('am_adam', .95, .94, 'Ugh!', 'Shit!'),
    'red': ('bm_lewis', .95, .88, 'Hah!', 'My crown!'),
    'regional': ('am_fenrir', .90, .90, 'Damn!', 'Aah!'),
    'joe': ('am_echo', .92, .86, 'Oof!', 'Oh, hell!'),
    'pink': ('af_alloy', 1.02, .98, '', ''),
    'black': ('af_river', .98, .94, '', ''),
    'aqua': ('af_nova', 1.05, 1.03, '', ''),
    'vipred': ('af_sarah', 1.01, 1., '', ''),
    'vipgold': ('af_nicole', .98, 1., '', ''),
}
LINES = {
    'lead': ["That isn't efficient!", "Productivity!", "You're a rookie!", "You're an amateur!"],
    'smoke': ["What's up, my dude?", "Fuckin' A!", "Back in a flash!"],
    'racer': ["Huh?!", "What the fuck did you say?!", "I'll beat you in a foot race!"],
    'wine': ["Rude!", "Fucker!", "Duke and Windsor, get over here!"],
    'supt': ["You're on my clock, asshole!", "I said no overtime!", "You call that a shift?"],
    'pink': ["Make it rain, Jeff!"],
    'black': ["Cash only, sweetheart!"],
    'aqua': ["Don't spend it all on weed!"],
    'vipred': ["We love you, Jeff!"],
    'vipgold': ["We love you, Jeff!"],
}
def main():
    assert len({v[0] for v in CAST.values()})==len(CAST)
    model=Path(os.environ.get('KOKORO_DIR',ROOT))
    opts=rt.SessionOptions()
    opts.intra_op_num_threads=3
    session=rt.InferenceSession(str(model/'kokoro-v1.0.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
    tts=kokoro_onnx.Kokoro.from_session(session,str(model/'voices-v1.0.bin'))
    cues={}
    with tempfile.TemporaryDirectory() as work:
        wav=Path(work)/'take.wav'
        for role,(voice,speed,pitch,pain,down) in CAST.items():
            bank={str(i):line for i,line in enumerate(LINES.get(role,[]))}
            if pain:bank.update(pain=pain,down=down)
            for suffix,text in bank.items():
                contact=suffix in ('pain','down')
                name='vc'+role+suffix
                samples,rate=tts.create(text,voice=voice,lang='en-gb' if voice[0]=='b' else 'en-us',speed=speed*(1.07 if contact else 1))
                sf.write(wav,samples,rate)
                gain=1.12 if contact else 1.8
                effects=(f'asetrate={round(rate*pitch)},aresample=22050,atempo={1/pitch:.4f},highpass=f=82,'
                         f'acompressor=threshold=0.06:ratio=4:makeup=3,volume={gain},'
                         'asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96')
                output=SOUNDS/(name+'.ogg')
                subprocess.run([get_ffmpeg_exe(),'-loglevel','error','-y','-i',str(wav),'-af',effects,
                               '-ac','1','-c:a','libvorbis','-q:a','4',str(output)],check=True)
                cues[name]=max(40,round(sf.info(output).duration*35)+13)
            print(role,voice,[cues['vc'+role+s] for s in bank],flush=True)
    print(json.dumps(cues))

if __name__=='__main__':
    main()
