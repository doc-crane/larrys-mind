"""Kokoro game voices for Corporate, Off the Clock and Dead Air. Offline regeneration only.
Use KOKORO_DIR as in voicecast.py. Each character has a fixed voice blend.
"""
from pathlib import Path
import os, subprocess, sys, tempfile
import numpy as np
import soundfile as sf
import onnxruntime as rt
from imageio_ffmpeg import get_ffmpeg_exe
from kokoro_onnx import Kokoro

ROOT = Path(__file__).resolve().parent
# dispatch alias, primary voice, secondary voice, primary weight, speed, pitch, effect, line
TAKES = [
 ('11','am_adam','am_fenrir',.53,1.07,.91,'pa','Exact change, asshole. That gate costs more than your car.'),
 ('12','am_santa','am_eric',.69,.98,.95,'room','I waxed this floor twice. You’re eating the next fucking guy.'),
 ('13','bm_george','am_liam',.60,1.04,.98,'pa','Santa’s not coming back, Larry. Tickets, please.'),
 ('14','af_heart','af_bella',.8,1.10,1.08,'pa','Attention shoppers. We are closed forever. Get the fuck out.'),
 ('15','af_jessica','bf_lily',.66,.96,.94,'phone','Please hold. Your life is important to us.'),
 ('16','bf_alice','af_nicole',.78,1.03,1.08,'room','Somebody made eighty copies of this prick.'),
 ('17','am_onyx','am_puck',.60,.97,1.02,'pa','Class of oh two, your cars are being towed in alphabetical order.'),
 ('18','af_aoede','af_kore',.72,.94,.89,'room','That’s a rental shoe, Larry. Keep the blood on the inside.'),
 ('19','bf_isabella','af_sky',.7,.93,.95,'echo','I cut the ending. You kept asking me to.'),
 ('20','am_santa','am_santa',1.,.91,1.06,'room','Dude. Your driveway’s like six miles long.'),
 ('21','am_michael','am_echo',.78,.91,.93,'echo','Hey, Larry. You’re late. Again.'),
 ('22','af_sky','bf_lily',.66,1.09,1.01,'phone','You owe us eleven grand in late fees. Cash or check?'),
 ('fare','bm_george','am_liam',.60,1.04,.98,'room','Your transfer expired in ninety eight. So did your haircut.'),
 ('hr','af_jessica','bf_lily',.66,.96,.94,'phone','You’re caller number one. You have been for seventeen fucking years.'),
 ('echo','am_michael','am_echo',.78,.91,.93,'echo','I covered one lousy Sunday. You never fucking came back!'),
 ('bot','am_fenrir','bm_lewis',.48,1.23,1.22,'phone','Package out!'),
 ("23","af_kore","af_sarah",0.63,1.06,0.93,"room","Larry, order sixty nine. Grab your ticket and get the hell out of my kitchen."),
 ("24","am_puck","am_eric",0.76,1.13,1.05,"phone","Return both tapes, asshole. The late fees are starting to breed."),
 ("25","bf_emma","af_heart",0.34,1.04,0.97,"pa","You want an encore? Turn both mixers on, you cheap bastard."),
 ("26","am_fenrir","am_onyx",0.63,0.98,0.92,"pa","You're live on one oh one point nine. Tell Chicago why you quit."),
 ("27","af_nova","af_bella",0.73,1.06,1.09,"echo","Three dates, one winner. Check your baggage for emotional damage."),
 ("host","am_fenrir","am_onyx",0.63,1.09,0.92,"pa","Don't touch that fucking dial!"),
]
FX={'room':'highpass=f=82','pa':'highpass=f=320,lowpass=f=4300,aecho=0.9:0.89:98:0.22',
    'phone':'highpass=f=380,lowpass=f=3500','echo':'highpass=f=85,aecho=0.85:0.85:65|165:0.35|0.17'}
def main():
    base=Path(os.environ['KOKORO_DIR'])
    model=base/'voices-v1.0.bin'
    opts=rt.SessionOptions()
    opts.intra_op_num_threads=3
    session=rt.InferenceSession(str(base/'kokoro-v1.0.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
    tts=Kokoro.from_session(session,str(model))
    only=set(sys.argv[1:])      # aliases to redo; none means all
    with np.load(model) as voices, tempfile.TemporaryDirectory() as tmp:
        for name,a,b,mix,speed,pitch,effect,line in TAKES:
            if only and name not in only: continue
            wav=Path(tmp)/'take.wav'
            audio,hz=tts.create(line.replace('’',"'"),voice=(mix*voices[a]+(1-mix)*voices[b]).astype('float32'),lang='en-gb' if a[0]=='b' else 'en-us',speed=speed)
            if name=='bot':
                t=np.arange(int(hz*.14))/hz
                beep=.35*np.sin(2*np.pi*(720*t+3900*t*t))*np.hanning(len(t))
                audio=np.concatenate([beep,audio*np.sign(np.sin(np.arange(len(audio))*np.pi*62/hz))*.22+audio*.78])
            sf.write(wav,audio,hz)
            dst=ROOT/'mod/sounds'/('future'+name+'.ogg')
            chain=(f'asetrate={round(hz*pitch)},aresample=22050,atempo={1/pitch:.4f},'+FX[effect]+
                   ',acompressor=threshold=0.06:ratio=4:makeup=3,volume=1.8,asoftclip=type=tanh:threshold=0.96,alimiter=limit=0.96')
            subprocess.run([get_ffmpeg_exe(),'-loglevel','error','-y','-i',str(wav),'-af',chain,'-ac','1','-c:a','libvorbis','-q:a','4',str(dst)],check=True)
            print(name,round(sf.info(dst).duration*35)+13,flush=True)
if __name__=='__main__':main()
