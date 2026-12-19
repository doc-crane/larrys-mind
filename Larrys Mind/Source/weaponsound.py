"""Synthesized weapon sounds: gunshots, the pump rack, the coach gun's break,
the firework launcher and its starburst, the bug zapper, the Mag-Lite and the
Gold Cannon. Every sound is built from filtered noise, tones and envelopes, so
nothing here is sampled from another game. Writes Oggs to mod/sounds/ (needs
FFmpeg with Vorbis on the PATH); the noise is seeded, so a rerun gives the same sounds. Run with python -I weaponsound.py.
"""
from pathlib import Path
import os,subprocess,tempfile,wave
import numpy as np
os.chdir(Path(__file__).parent)
SR=44100
rng=np.random.default_rng(1998)

def t(d): return np.arange(int(SR*d))/SR
def noise(d): return rng.uniform(-1,1,int(SR*d))
def env(d,attack=0.002,decay=0.2,curve=1.0):
    x=t(d);a=np.clip(x/attack,0,1);return a*np.exp(-x/decay)**curve
def lpf(x,cut):
    # fast FFT low-pass (brick wall softened)
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR)
    X*=1/(1+(f/cut)**4);return np.fft.irfft(X,len(x))
def hpf(x,cut):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR)
    X*=1/(1+(cut/np.maximum(f,1))**4);return np.fft.irfft(X,len(x))
def bpf(x,lo,hi): return hpf(lpf(x,hi),lo)
def mix(n,*parts):
    out=np.zeros(int(SR*n))
    for at,sig in parts:
        i=int(SR*at);j=min(len(out),i+len(sig));out[i:j]+=sig[:j-i]
    return out
def sweep(d,f0,f1,shape='sin'):
    x=t(d);f=f0*(f1/f0)**(x/d);ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph) if shape=='sin' else 2*((ph/(2*np.pi))%1)-1
def clack(d=0.06,freq=2400,bright=6000,decay=0.012):
    return bpf(noise(d),freq*0.5,bright)*env(d,0.0005,decay)+0.4*np.sin(2*np.pi*freq*t(d))*env(d,0.0005,decay*1.6)
def room(x,amt=0.25,length=0.35):
    """A small slapback room so shots don't sound dry in the desert."""
    ir=noise(length)*np.exp(-t(length)/(length/5));ir[0]=1/amt
    ir=lpf(ir,5000)
    y=np.convolve(x,ir)[:len(x)+int(SR*length)]*amt
    return y
def shot(d,body,crack,thump_f,decay,tail):
    n=noise(d)
    s=lpf(n,body)*env(d,0.0008,decay)*1.0
    s+=hpf(n,crack)*env(d,0.0003,decay*0.18)*0.8
    s+=np.sin(2*np.pi*thump_f*t(d)*(1-0.35*t(d)/d))*env(d,0.001,decay*0.9)*0.9
    s+=lpf(noise(d),900)*env(d,0.02,tail)*0.35
    return s
def norm(x,peak=0.9):
    return x/np.max(np.abs(x))*peak

def save(name,x,peak=0.9):
    x=norm(x,peak);x=np.concatenate([x,np.zeros(int(SR*0.02))])
    w=Path(tempfile.gettempdir())/f'lm-{name}.wav'
    with wave.open(str(w),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR)
        f.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(w),'-c:a','libvorbis','-q:a','5',f'mod/sounds/{name}.ogg'],check=True)
    print(name)

def build():
    # The Nine: tight crack with a short room
    s=shot(0.45,3200,2500,140,0.06,0.18);save('wnine',room(s,0.18))
    # Tec-9: snappier, brighter, shorter, a little rattle of the bolt
    s=shot(0.3,4200,3000,170,0.045,0.12)+mix(0.3,(0.035,clack(0.04,3100,8000,0.008)*0.35))
    save('wtec',room(s,0.14))
    # Ranch pump: heavy boom
    s=shot(1.1,1800,1800,78,0.16,0.42)+shot(1.1,1100,1500,52,0.22,0.5)*0.5
    save('wpump',room(s,0.25,0.5))
    # rack: shuck back, shuck forward
    r=mix(0.55,(0.0,clack(0.09,1400,7000,0.02)),(0.02,lpf(noise(0.08),2000)*env(0.08,0.004,0.03)*0.6),
              (0.2,clack(0.1,1700,7000,0.022)),(0.215,clack(0.05,3000,9000,0.01)*0.6))
    save('wpumprack',r,0.75)
    # coach gun: both barrels, bigger and longer, a double crack
    s=mix(1.4,(0,shot(1.3,1600,1600,62,0.2,0.55)),(0.012,shot(1.3,1300,1600,55,0.22,0.6)*0.8))
    save('wcoach',room(s,0.3,0.6))
    save('wcoachopen',mix(0.35,(0,clack(0.08,900,5000,0.02)),(0.06,clack(0.12,600,3000,0.04)*0.7)),0.7)
    save('wcoachload',mix(0.4,(0,clack(0.05,2000,7000,0.01)*0.8),(0.09,clack(0.05,2200,7000,0.01)*0.8),
                           (0.16,lpf(noise(0.12),1500)*env(0.12,0.003,0.03)*0.5)),0.6)
    save('wcoachclose',mix(0.3,(0,clack(0.14,700,4500,0.03)),(0.0,np.sin(2*np.pi*190*t(0.14))*env(0.14,0.001,0.04)*0.5)),0.8)
    # firework launcher: lighter click, fizz, whoosh up, pop
    fizz=hpf(noise(0.6),3000)*env(0.6,0.01,0.3)*0.25
    whoosh=bpf(noise(0.7),300,4000)*env(0.7,0.03,0.25)
    whoosh*=0.6+0.4*sweep(0.7,6,40)
    pop=shot(0.6,2200,2000,95,0.08,0.2)
    save('wlaunch',mix(1.1,(0,clack(0.03,3500,9000,0.005)*0.4),(0.0,fizz),(0.05,pop*0.9),(0.06,whoosh*0.9)))
    # starburst: deep boom then a long crackle of little pops
    boom=shot(1.6,900,1200,48,0.3,0.7)
    crack=np.zeros(int(SR*1.8))
    for i in range(140):
        at=0.15+rng.gamma(2.0,0.25)
        if at>1.7: continue
        p=clack(0.02,rng.uniform(2500,6000),11000,0.003)*rng.uniform(0.15,0.5)
        j=int(at*SR);crack[j:j+len(p)]+=p[:len(crack)-j]
    save('wburst',room(mix(1.8,(0,boom),(0,crack)),0.3,0.6))
    # whistle as the shell flies
    save('wwhistle',sweep(0.9,2600,1200)*env(0.9,0.05,0.5)*0.5+hpf(noise(0.9),4000)*env(0.9,0.05,0.4)*0.15,0.6)
    # bug zapper: the backyard ZZAP, buzz with a drop in pitch
    x=t(0.4)
    buzz=np.sign(np.sin(2*np.pi*120*x))*0.4+sweep(0.4,2400,600,'saw')*0.5
    z=(buzz+bpf(noise(0.4),1500,9000)*0.9)*env(0.4,0.002,0.09)
    z*=0.6+0.4*(rng.uniform(0,1,len(z))>0.35)
    save('wzap',z,0.8)
    zz=np.zeros(int(SR*0.45))
    for i in range(10):
        at=rng.uniform(0,0.3);p=bpf(noise(0.03),2000,10000)*env(0.03,0.0005,0.006)*rng.uniform(0.4,1)
        j=int(at*SR);zz[j:j+len(p)]+=p
    zz+=np.sign(np.sin(2*np.pi*120*t(0.45)))*env(0.45,0.002,0.08)*0.3
    save('wzaphit',zz,0.75)
    # Mag-Lite: a swish, and a hollow aluminium thunk on contact
    save('wswing',bpf(noise(0.25),400,2500)*np.sin(np.pi*t(0.25)/0.25)**2*0.8,0.45)
    th=lpf(noise(0.25),700)*env(0.25,0.001,0.04)+np.sin(2*np.pi*95*t(0.25))*env(0.25,0.001,0.05)
    th+=(np.sin(2*np.pi*1730*t(0.25))+0.6*np.sin(2*np.pi*2610*t(0.25)))*env(0.25,0.001,0.06)*0.12
    save('wmaghit',th,0.85)
    # Gold Cannon: a rising chime with coins, then a big golden boom
    ch=np.zeros(int(SR*0.9))
    for k,f in enumerate((523,659,784,1047,1319)):
        p=(np.sin(2*np.pi*f*t(0.4))+0.3*np.sin(2*np.pi*f*2.01*t(0.4)))*env(0.4,0.003,0.12)
        j=int(k*0.1*SR);ch[j:j+len(p)]+=p*0.5
    for i in range(30):
        at=rng.uniform(0,0.65);p=clack(0.04,rng.uniform(3500,7000),12000,0.01)*0.25
        j=int(at*SR);ch[j:j+len(p)]+=p[:len(ch)-j]
    ch+=sweep(0.9,120,480)*np.linspace(0,1,len(ch))**2*0.4
    save('wgoldcharge',ch,0.8)
    gb=shot(1.8,1200,1500,55,0.35,0.8)
    rain=np.zeros(int(SR*1.8))
    for i in range(80):
        at=0.1+rng.gamma(2,0.25)
        if at>1.7: continue
        p=clack(0.05,rng.uniform(3500,7500),12000,0.012)*rng.uniform(0.1,0.35)
        j=int(at*SR);rain[j:j+len(p)]+=p[:len(rain)-j]
    save('wgoldburst',room(gb+rain,0.3,0.6))
    # weapon pickup: a quick double click-clack
    save('wpickup',mix(0.3,(0,clack(0.05,1800,7000,0.012)),(0.08,clack(0.06,1200,6000,0.016))),0.7)

if __name__=='__main__':
    build()
