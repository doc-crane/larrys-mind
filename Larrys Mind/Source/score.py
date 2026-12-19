"""General MIDI score. 96 ticks/quarter, no sampled recordings or external files."""
from pathlib import Path
import struct,random
folder=Path(__file__).resolve().parent/'mod/music'
folder.mkdir(exist_ok=True)
def vlq(v):
    buf=[v&127]
    while v>127:
        v>>=7
        buf.insert(0,(v&127)|128)
    return bytes(buf)
def song(name,bpm,voices,gain=1.0):
    # gain lifts a whole piece (channel volumes and note velocities) to sit level with the others.
    global events,velgain
    velgain=gain
    events=[(0,b'\xff\x51\x03'+round(60000000/bpm).to_bytes(3,'big'))]
    for ch,(prog,vol,pan) in enumerate(voices):
        events.extend([(0,bytes([192+ch,prog])),(0,bytes([176+ch,7,min(127,round(vol*gain))])),(0,bytes([176+ch,10,pan]))])
    title=name.encode('ascii')
    events.append((0,b'\xff\x03'+vlq(len(title))+title))
def note(ch,t,n,dur,v):
    v=max(1,min(127,round(v*velgain)))
    events.extend([(round(t*24),bytes([144+ch,n,v])),(round((t+dur)*24),bytes([128+ch,n,0]))])
def finish(tag,steps):
    track=b'';prev=0
    for t,data in sorted(events):
        track+=vlq(t-prev)+data;prev=t
    track+=vlq(steps*24-prev)+b'\xff\x2f\x00'
    (folder/(tag+'.mid')).write_bytes(b'MThd'+struct.pack('>IHHH',6,0,1,96)+b'MTrk'+struct.pack('>I',len(track))+track)

def intro():
    # Two slow bars at half time. A small instrumental nod to Tha Crossroads.
    song('Tha Crossroads - Tempo radio',72,[(4,98,62),(48,64,47),(33,101,64),(10,64,78),(52,60,76)])
    for t,n in enumerate([30,32,33,33,30,32,33,33]):
        note(2,t*4,n,3.85,105)
        for pitch in {30:[54,57,61],32:[56,59,63],33:[57,61,64]}[n]:
            note(1,t*4,pitch,3.9,66)
    for n in [68,71]:note(4,0,n,30,52)
    for t,n,du in [(0,76,2.8),(3,75,1),(4,76,2),(6,78,1.9),(8,80,5.5),(14,76,1),(16,68,5),(22,73,1.7),(24,71,4),(29,66,1),(30,68,1.8)]:
        note(0,t,n,du,103);note(3,t+.15,n-12,du*.8,63)
    for t in range(0,32,2):note(9,t,42,.7,48 if t%4 else 75)
    for t in (0,7,10,16,18,23,26):note(9,t,36,1,102)
    for t in (4,12,20,28):note(9,t,38,.8,86);note(9,t+.08,39,.6,74)
    finish('LMTEMPO',32)

# ---------------------------------------------------------------- combat tracks
# Four separate pieces, one per map, each with its own band, groove, key and form.
# Times are in sixteenth notes from the start of the track.

def seq(ch, t0, pattern, root, vel=100, gate=.9, chord=(0,), step=1):
    """Play a step pattern. Tokens: a semitone offset, '-' to hold the last note, '.' for a rest."""
    toks = pattern.split()
    i = 0
    while i < len(toks):
        tok = toks[i]
        if tok in '.-':
            i += 1; continue
        length = 1
        while i + length < len(toks) and toks[i + length] == '-':
            length += 1
        for c in chord:
            note(ch, t0 + i * step, root + int(tok) + c, length * step * gate, vel)
        i += length

def drums(t0, bars, kick='', snare='', hat='', ride='', open_hat='', length=16):
    for b in range(bars):
        t = t0 + b * length
        for line, n, v in ((kick, 36, 112), (snare, 38, 110), (hat, 42, 70), (ride, 51, 78), (open_hat, 46, 84)):
            for k, c in enumerate(line.replace(' ', '')):
                if c == 'x': note(9, t + k, n, .8, v)
                elif c == 'o': note(9, t + k, n, .8, v - 34)
                elif c == 'X': note(9, t + k, n, .8, min(127, v + 12))

def crash(t):note(9, t, 49, 4, 108)
def fill(t, toms=(50, 48, 47, 45, 43, 41)):
    for j, n in enumerate(toms): note(9, t + j * (8 / len(toms)) + 8, n, .8, 112)

def kiln_teeth():
    """01 Visiting Arizona. Desert thrash: palm-muted E chug, a spaghetti-western trumpet and a gallop."""
    song('Kiln Teeth', 152, [(30,104,28),(30,98,100),(34,112,64),(29,90,70),(56,92,58),(48,58,64),(14,70,80)], 1.0)
    E = 40
    riff_a = '0 0 . 0 0 . 1 . 0 0 . 0 4 . 3 1'
    riff_b = '0 0 . 0 0 . 7 . 0 0 . 0 8 . 7 5'
    gallop = '0 . 0 0 0 . 0 0 0 . 0 0 3 . 1 .'
    kick_chug = 'x.xx x.x. xx.x x.x.'
    for bar in range(64):
        t = bar * 16; sec = bar // 8
        if sec in (0, 1, 4):
            pat = riff_a if bar % 2 == 0 else riff_b
            for ch in (0, 1): seq(ch, t + .06 * ch, pat, E, 108, .55, (0, 7))
            seq(2, t, pat, E - 12, 112, .6)
            drums(t, 1, kick=kick_chug, snare='....x.......x...', hat='x.x.x.x.x.x.x.x.')
        elif sec in (2, 6):
            # Climbing section: the riff moves E, G, A, B♭ like a heat shimmer.
            root = E + (0, 3, 5, 6)[(bar // 2) % 4]
            for ch in (0, 1): seq(ch, t + .06 * ch, gallop, root, 106, .55, (0, 7))
            seq(2, t, gallop, root - 12, 110, .6)
            drums(t, 1, kick='x.xx x.xx x.xx x.xx', snare='....x.......x...', ride='x.x.x.x.x.x.x.x.')
        elif sec == 3:
            # Half-time breakdown: ringing chords, toms and a church-bell hit on the one.
            chord = (0, 1, 4, 3)[(bar - 24) // 2]
            for ch in (0, 1): seq(ch, t, '0 - - - - - - - . . 0 . 0 - - -', E + chord, 110, .96, (0, 7, 12))
            seq(2, t, '0 - - - - - - - . . 0 . 0 - - -', E - 12 + chord, 112, .96)
            if bar % 2 == 0: note(6, t, E + 24 + chord, 12, 84)
            drums(t, 1, kick='x.......x.x.....', snare='........x.......', hat='x...x...x...x...')
        else:
            for ch in (0, 1): seq(ch, t + .06 * ch, riff_a, E, 110, .55, (0, 7))
            seq(2, t, riff_a, E - 12, 112, .6)
            drums(t, 1, kick='xxxx xxxx xxxx xxxx', snare='....x.......x...', hat='x.x.x.x.x.x.x.x.')
        if bar % 8 == 0: crash(t)
        if bar % 8 == 7: fill(t)
    # Western trumpet call over the second verse, answered by the lead guitar later.
    call = ['12 - - - 13 - 16 - 15 - 13 - 12 - - -', '. . 12 13 16 - 19 - 17 - 16 - 13 - - -',
            '12 - - - 13 - 16 - 19 - 20 - 19 - 16 -', '17 - 16 - 13 - 12 - - - - - - - - -']
    for k in range(8): seq(4, (8 + k) * 16, call[k % 4], E + 12, 96, .92)
    solo = ['24 - 25 - 28 - 25 24 - 22 - 20 - 19 -', '20 - 22 - 24 - 25 - 28 - 31 - 28 - - -',
            '31 - - 32 31 28 - 25 - 24 - 22 - 24 -', '25 - 24 - 20 - 19 - 16 - - - - - - -']
    for k in range(8): seq(3, (16 + k) * 16, solo[k % 4], E, 98, .9)
    for k in range(8):
        seq(3, (32 + k) * 16, call[k % 4], E + 12, 100, .9)
        seq(4, (32 + k) * 16, call[k % 4], E + 16, 80, .9)
    for k in range(8): note(5, (24 + k) * 16, E + 12 + (0, 1, 4, 3)[k // 2], 15.5, 70)
    finish('LMRUN1', 64 * 16)

def higgins_after_dark():
    """02 Elk Grove Village. Night-drive industrial funk in D: synth bass, choked guitar, brass hits."""
    song('Higgins After Dark', 112, [(38,112,64),(28,82,34),(61,96,86),(4,78,52),(81,84,70),(49,64,64),(118,80,64)], 1.13)
    D = 38
    bass = ['0 . 0 12 . 0 . 10 . 0 . 7 . 5 3 .', '0 . 0 12 . 0 . 10 . 0 . 12 . 15 17 .',
            '5 . 5 17 . 5 . 15 . 5 . 12 . 10 8 .', '7 . 7 19 . 7 . 17 . 19 . 7 . 10 12 .']
    chops = '. . x . . . x . . . x . . x . x'
    chords = [(0, 3, 7, 10), (0, 3, 7, 10), (5, 9, 12, 15), (7, 10, 14, 17)]
    for bar in range(48):
        t = bar * 16; sec = bar // 8; ph = bar % 4
        if sec != 3:
            seq(0, t, bass[ph], D, 110, .7)
            for k, c in enumerate(chops.split()):
                if c == 'x':
                    for iv in chords[ph]: note(1, t + k, D + 24 + iv, .5, 74)
            drums(t, 1, kick='x......x..x.....', snare='....x..o....x..o', hat='xoxoxoxoxoxoxoxo')
        else:
            # Breakdown: just bass, the electric piano and a dripping synth tom.
            seq(0, t, '0 - - - . . . . 0 - - - . . 7 .', D + (0, 0, 5, 7)[ph], 104, .9)
            note(6, t + 6, 50, 1, 82); note(6, t + 14, 45, 1, 82)
            drums(t, 1, kick='x.........x.....', hat='x...x...x...x...')
        if sec in (1, 2, 4, 5) and bar % 2 == 0:
            for iv in chords[ph]: note(2, t, D + 24 + iv, 1.2, 104); note(2, t + 3, D + 24 + iv, 1, 92)
        for iv in chords[ph]: note(3, t, D + 36 + iv, 15, 50 if sec != 3 else 70)
        if sec in (2, 5):
            for iv in chords[ph][:3]: note(5, t, D + 12 + iv, 16, 62)
        if bar % 8 == 0: crash(t)
        if bar % 8 == 7: fill(t, (48, 47, 45, 43))
    hook = ['12 - 15 - 17 . 15 12 - - 10 - 12 - - -', '. . 15 17 19 - 17 15 - 12 - 10 - 12 - -',
            '17 - 19 - 20 . 19 17 - 15 - 12 - 15 - -', '19 - - - 22 - 21 - 19 - 17 - 14 - - -']
    for k in range(8): seq(4, (8 + k) * 16, hook[k % 4], D + 24, 92, .9)
    for k in range(8): seq(4, (32 + k) * 16, hook[k % 4], D + 36, 96, .85)
    finish('LMRUN2', 48 * 16)

def closing_time():
    """03 Woodfield Mall, 1998. Starts as store muzak, then the lights cut and it turns into a
    late-90s electro-industrial run: arpeggiated synth bass, square lead and orchestra stabs."""
    song('Closing Time', 126, [(4,80,52),(11,76,76),(32,84,64),(38,116,64),(80,90,64),(90,72,40),(55,100,64),(87,74,88)], 1.18)
    Fs = 42
    prog = [(0, 3, 7, 10), (-4, 0, 3, 7), (-7, -3, 0, 3), (-2, 2, 5, 9)]   # F#m7  Dmaj7  Bm7  E
    # Muzak intro: soft bossa electric piano and vibraphone, the music you hear at 8:59 PM.
    for bar in range(8):
        t = bar * 16; ch = prog[bar % 4]
        for k in (0, 3, 6, 10, 12):
            for iv in ch: note(0, t + k, Fs + 12 + iv, 1.6, 62 + (10 if k == 0 else 0))
        seq(2, t, '0 . . 7 - - 0 . . . 7 . 12 . 7 .', Fs - 12 + ch[0], 80, .8)
        drums(t, 1, ride='x.xx x.xx x.xx x.xx', kick='x.....x.x.......')
    vib = ['19 - - - 17 - 15 - 14 - - - - - . .', '15 - - - 14 - 12 - 10 - - - 12 - 14 -',
           '15 - - - 14 - 10 - 7 - - - - - . .', '12 - 14 - 15 - 17 - 19 - - - - - - -']
    for k in range(8): seq(1, k * 16, vib[k % 4], Fs + 12, 70, .95)
    # The tape stops: an orchestra stab, then the run.
    note(6, 128, Fs + 12, 6, 120); note(6, 128, Fs + 24, 6, 112)
    arp = '0 12 7 12 3 12 7 12 0 12 7 12 3 12 10 12'
    lead = ['12 - - 15 - - 19 - 17 - 15 - 12 - 10 -', '12 - - 15 - - 19 - 22 - - - 19 - - -',
            '24 - 22 - 19 - 17 - 19 - - - 15 - 17 -', '19 - - - 17 - 15 - 14 - 15 - 17 - 19 -']
    for bar in range(8, 56):
        t = bar * 16; sec = (bar - 8) // 8; ch = prog[bar % 4]
        if sec == 3:
            # The power is out in the food court: pad, heartbeat kick, and the muzak melody detuned.
            for iv in ch: note(5, t, Fs + 12 + iv, 16, 64)
            seq(1, t, vib[bar % 4], Fs + 11, 58, .95)
            drums(t, 1, kick='x..x............')
            continue
        seq(3, t, arp, Fs - 12 + ch[0], 104, .45)
        for iv in ch[:3]: note(5, t, Fs + 12 + iv, 16, 54)
        drums(t, 1, kick='x...x...x...x...', snare='....x.......x...', hat='x.x.x.x.x.x.x.x.', open_hat='..x...x...x...x.')
        if bar % 2 == 0:
            for iv in (0, 7, 12): note(6, t, Fs + ch[0] + iv, 2, 104); note(6, t + 6, Fs + ch[0] + iv, 1, 92)
        if sec in (1, 2, 4):
            seq(4, t, lead[bar % 4], Fs + 12, 98, .9)
        if sec == 2:
            seq(7, t, lead[(bar + 2) % 4], Fs + 7, 70, .9)
        if bar % 8 == 0: crash(t)
        if bar % 8 == 7: fill(t, (45, 45, 41, 41))
    finish('LMRUN3', 56 * 16)

def last_ride():
    """04 Rotary Fest, 2002. A carnival waltz gone punk: calliope tune, tuba oom-pah and guitar pah-pah in 3/4."""
    song('Last Ride at Lions Park', 186, [(82,100,64),(58,110,64),(30,92,34),(30,88,94),(9,70,80),(21,70,50),(73,80,72)], 1.1)
    G = 43
    bar_len = 12   # 3/4 in sixteenths
    harm = [0, 0, 7, 7, 5, 5, 0, 7, 0, 0, 3, 3, 5, 7, 0, 0]
    tune = ['7 - - - 8 - 7 - - - 5 -', '3 - - - 2 - 0 - - - - -', '2 - - - 3 - 5 - - - 7 -', '8 - - - 7 - 5 - - - - -',
            '10 - - - 12 - 13 - - - 12 -', '10 - - - 8 - 7 - - - - -', '7 - - - 5 - 3 - - - 2 -', '0 - - - - - - - - - . .']
    for bar in range(64):
        t = bar * bar_len; sec = bar // 16; r = G + harm[bar % 16] - (12 if harm[bar % 16] > 5 else 0)
        note(1, t, r - 12, 3, 112)                       # oom
        for k in (4, 8):                                  # pah pah
            for ch in (2, 3):
                for iv in (0, 7, 12): note(ch, t + k + .05 * ch, r + 12 + iv, 2.2, 92)
        note(1, t + 6, r - 5, 2, 90) if bar % 2 else None
        if sec == 2:
            # Fast punk section: straight driving eighths and the whistle doubling the tune.
            for k in range(0, 12, 2): note(9, t + k, 36, .8, 110 if k == 0 else 92)
            for k in (4, 8): note(9, t + k, 38, .8, 112)
        else:
            note(9, t, 36, .8, 112); note(9, t + 4, 38, .8, 100); note(9, t + 8, 38, .8, 100)
            for k in range(0, 12, 2): note(9, t + k, 42, .6, 64)
        if sec != 1: seq(0, t, tune[bar % 8], G + 12 + (0 if bar % 16 < 8 else 12), 100, .92)
        else:
            # Second strain: the glockenspiel and accordion answer each other over a C minor turn.
            seq(4, t, tune[(bar + 4) % 8], G + 24, 84, .9)
            for iv in (0, 3, 7): note(5, t, r + 12 + iv, 11, 64)
        if sec == 2: seq(6, t, tune[bar % 8], G + 24, 82, .9)
        if bar % 8 == 0: crash(t)
        if bar % 16 == 15:
            for k in range(12): note(9, t + k, 38, .6, 70 + k * 4)
    finish('LMRUN4', 64 * bar_len)

intro()
kiln_teeth()
higgins_after_dark()
closing_time()
last_ride()
