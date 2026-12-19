"""General MIDI score. 96 ticks/quarter, no sampled recordings or external files."""
from pathlib import Path
import struct,random,math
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

# ================================================================ Chapter 2
# Six more pieces, one per map, each a different band again. None of them is a
# remix of another track except MAP10, which is meant to be a warped dream of
# Chapter 1.

def bend(ch, t, amount):
    """Pitch wheel, -1..1 of the default two-semitone range."""
    v = max(0, min(16383, round(8192 + amount * 8191)))
    events.append((round(t * 24), bytes([224 + ch, v & 127, v >> 7])))

def gate_c17():
    """05 O'Hare, Terminal 1. Jungle at 172: chopped breakbeat, a rolling reese bass, the
    terminal chime and the neon tunnel's pad. Friday night, last bank of arrivals."""
    song('Gate C17', 172, [(38,116,64),(39,84,64),(11,86,40),(89,72,64),(81,86,84),(9,70,30),(50,66,90),(102,60,64)], .97)
    A = 33
    # Am  F  C  G, then Am  F  Dm  E for the turn.
    roots = [0, -4, 3, -2, 0, -4, 5, 7]
    pads = [(0,3,7,10),(0,4,7,11),(0,4,7,9),(0,4,7,10),(0,3,7,10),(0,4,7,11),(0,3,7,10),(0,4,7,10)]
    # Two bar break, chopped like a sampler: kick K, snare S, ghost g, hat h.
    brk = ['K.h.S.hK..KhS.h.', 'K.h.S.h.gKK.S.hg', 'K.hKS.h..KhgS.Kh', 'K.h.S.hK.gKhS.SS']
    def breakbeat(t, k):
        for i, c in enumerate(brk[k % 4]):
            if c == 'K': note(9, t + i, 36, .8, 116)
            elif c == 'S': note(9, t + i, 38, .8, 112); note(9, t + i, 40, .6, 70)
            elif c == 'g': note(9, t + i, 38, .5, 58)
            elif c == 'h': note(9, t + i, 42, .5, 66)
        for i in range(0, 16, 2): note(9, t + i + 1, 44, .4, 46)
    # Terminal chime: three falling tones, then an answer a step higher.
    chime = [(0, 28), (3, 24), (6, 19), (12, 26)]
    reese = ['0 - - - - - - . 0 - 12 . 0 - - .', '0 - - - . . 0 - - - 7 - 5 - 3 -']
    lead = ['12 - - - 15 - 14 - 12 - 10 - 12 - - -', '19 - - - 17 - 15 - 14 - 12 - 14 - 15 -',
            '17 - - - 15 - 14 - 12 - - - 10 - 12 -', '14 - - - - - 12 - 11 - - - - - - -']
    for bar in range(72):
        t = bar * 16; sec = bar // 8; ph = (bar // 2) % 8; r = A + roots[ph]
        if sec == 0:
            # The arrivals hall: pad and chime only, the break filtered down to a hat.
            for iv in pads[ph]: note(3, t, r + 36 + iv, 16, 60)
            for i in range(0, 16, 2): note(9, t + i, 42, .4, 40 + i * 2)
            if bar % 2 == 0:
                for dt, n in chime: note(2, t + dt, A + 36 + n - 12, 2.6, 84)
            if bar == 7: fill(t, (50, 50, 48, 47, 45, 43, 41, 41))
            continue
        if sec in (4,):
            # The tunnel: moving walkway half-time, pad swells and the chime echoed.
            for iv in pads[ph]: note(3, t, r + 24 + iv, 16, 74); note(7, t, r + 36 + iv, 16, 40)
            note(9, t, 36, .8, 110); note(9, t + 8, 38, .8, 104)
            for i in range(0, 16, 4): note(9, t + i + 2, 42, .4, 56)
            seq(0, t, '0 - - - - - - - - - - - - - - -', r - 12 + 12, 96, .98)
            for dt, n in chime: note(5, t + dt, A + 36 + n, 3.5, 70); note(5, t + dt + 1.5, A + 36 + n, 2, 38)
            continue
        breakbeat(t, bar)
        seq(0, t, reese[bar % 2], r, 112, .9)
        seq(1, t + .1, reese[bar % 2], r + 12, 60, .9)
        for iv in pads[ph]: note(3, t, r + 36 + iv, 16, 50)
        if sec in (2, 3, 6, 7):
            seq(4, t, lead[bar % 4], A + 24, 98, .92)
        if sec in (1, 5) and bar % 2 == 0:
            for dt, n in chime: note(2, t + dt, A + 36 + n - 12, 2.2, 90)
        if sec == 3 and bar % 4 == 3:
            for i in range(12, 16): note(9, t + i, 38, .4, 80 + i * 2)
        # Jet roar under the last section: a long sweep with the pitch climbing.
        if sec == 7 and bar % 4 == 0:
            note(7, t, A + 12, 64, 70)
            for k in range(64): bend(7, t + k, -1 + k / 32)
        if bar % 8 == 0: crash(t)
        if bar % 8 == 7: fill(t, (50, 48, 47, 45, 43, 41))
    bend(7, 72 * 16 - 1, 0)
    finish('LMRUN5', 72 * 16)

def kickoff_keynote():
    """06 Rosemont, Regional Kickoff 2002. Corporate motivational synth-pop that has been
    on a loop since 7 AM: gated drums, slap bass, synth brass, E. piano, applause stings."""
    song('Kickoff Keynote', 118, [(36,108,64),(62,98,64),(4,78,40),(81,90,84),(48,64,64),(126,82,64),(56,88,48),(11,74,96)], 1.08)
    Bb = 46
    # Bb  Gm  Eb  F  (sunny keynote) / Bbm Gb Db F (the pitch deck catches fire)
    happy = [(0,(0,4,7,11)),(-3,(0,3,7,10)),(-7,(0,4,7,11)),(-5,(0,4,7,10))]
    dark = [(0,(0,3,7,10)),(-4,(0,4,7,11)),(3,(0,4,7,11)),(-5,(0,4,7,10))]
    slap = '0 . 12 0 . 0 12 . 0 . 12 . 10 . 7 .'
    fanfare = ['12 - - 12 14 - 16 - 19 - - - - - . .', '17 - 16 - 14 - 12 - 14 - - - 9 - - -',
               '12 - - 12 14 - 16 - 19 - 21 - 23 - 24 -', '- - - - 19 - - - 21 - 19 - 17 - 16 -']
    fanfare_m = ['12 - - 12 13 - 15 - 19 - - - - - . .', '18 - 17 - 15 - 13 - 15 - - - 10 - - -',
                 '12 - - 12 13 - 15 - 19 - 20 - 22 - 24 -', '- - - - 19 - - - 20 - 19 - 17 - 16 -']
    for bar in range(64):
        t = bar * 16; sec = bar // 8; minor = sec in (3, 4, 6)
        r0, ch = (dark if minor else happy)[bar % 4]
        r = Bb + r0
        if sec == 0 and bar < 2:
            # House lights down: one applause swell and the stage pad.
            note(5, t, 60, 16, 80)
            for iv in ch: note(4, t, r + 24 + iv, 16, 70)
            continue
        drums(t, 1, kick='x.....x...x.....', snare='....X.......X...', hat='x.xxx.xxx.xxx.xx')
        if sec in (2, 5, 7):
            drums(t, 1, open_hat='..x...x...x...x.')
            note(9, t + 4, 39, .8, 96); note(9, t + 12, 39, .8, 96)
        seq(0, t, slap, r - 12, 112, .5)
        for k in (0, 3, 6, 10, 12):
            for iv in ch: note(2, t + k, r + 24 + iv, 1.4, 72)
        for iv in ch[:3]: note(4, t, r + 12 + iv, 16, 50)
        if sec in (1, 2, 4, 5, 7):
            seq(1, t, (fanfare_m if minor else fanfare)[bar % 4], Bb + 12, 104, .9, (0, -5) if sec != 1 else (0,))
        if sec in (3, 6):
            # Breakout session: the square lead quotes the jingle against the minor chords.
            seq(3, t, fanfare_m[(bar + 1) % 4], Bb + 24, 92, .7)
            note(7, t, r + 36, 1, 80); note(7, t + 8, r + 43, 1, 70)
        if sec == 7 and bar % 2 == 0:
            seq(6, t, '24 - - 24 - - 26 - 28 - - - - - - -', Bb, 96, .9)
        if bar % 8 == 0: crash(t); note(5, t, 60, 6, 74)
        if bar % 8 == 7:
            fill(t, (48, 48, 45, 45, 41, 41))
    finish('LMRUN6', 64 * 16)

def joust():
    """07 Medieval Times, Schaumburg. A 12/8 gallop: harpsichord and recorder over
    galloping guitars, herald trumpets, timpani and a horse-hoof woodblock.
    Units are eighth notes here (12 to the bar), which is why the tempo reads 103.5."""
    song('Joust on Roselle Road', 103.5, [(6,92,40),(74,100,84),(30,96,24),(30,92,104),(34,108,64),(56,100,64),(47,104,64),(52,64,64)], 1.22)
    D = 38
    bar_len = 12
    harm = [0, 0, -2, -2, -4, -4, -5, -5, 0, 0, 3, 3, 5, 5, 7, 7]
    gallop = '0 . 0 0 . 0 0 . 0 0 . 0'
    tune = ['12 - 13 15 - 13 12 - 10 9 - 7', '5 - 7 9 - 10 12 - - - - -',
            '12 - 13 15 - 17 19 - 17 15 - 13', '12 - 10 9 - 10 12 - - . . .']
    herald = '0 . 0 0 - - 7 - - 12 - -'
    for bar in range(64):
        t = bar * bar_len; sec = bar // 16; r = D + harm[bar % 16]
        tri = (0, 3, 7) if harm[bar % 16] in (0, 5, -5) else (0, 4, 7)
        # Hooves: woodblock on the gallop, always.
        for k, c in enumerate(gallop.split()):
            if c != '.': note(9, t + k, 76 if k % 3 else 77, .6, 84)
        if sec == 0 and bar < 4:
            # The lights go down in the arena and the herald calls the knights in.
            seq(5, t, herald, D + 12 + (0 if bar % 2 == 0 else 5), 108, .95, (0, 7))
            note(6, t, D - 2, 2, 116); note(6, t + 9, D - 2, 1, 96)
            continue
        if sec != 2:
            for ch in (2, 3): seq(ch, t + .05 * (ch - 2), gallop, r, 104, .5, (0, 7))
            seq(4, t, gallop, r - 12, 112, .55)
            note(9, t, 36, .8, 116); note(9, t + 6, 38, .8, 108)
            for k in (3, 9): note(9, t + k, 36, .8, 96)
            for k in range(0, 12, 3): note(9, t + k, 42, .5, 64)
            seq(0, t, '0 7 12 7 0 7 12 7 0 7 12 7', r + 12, 66, .5, (0,))
        else:
            # Banquet: the band drops out, harpsichord and recorder play the court dance.
            for k in range(0, 12, 3):
                for iv in tri: note(0, t + k, r + 12 + iv, 2.5, 74)
            for iv in tri: note(7, t, r + 24 + iv, 12, 54)
            note(9, t, 36, .8, 70)
        if sec in (1, 2): seq(1, t, tune[bar % 4], D + 12, 98, .95)
        if sec == 3:
            seq(1, t, tune[bar % 4], D + 24, 92, .95)
            seq(5, t, tune[(bar + 2) % 4], D + 12, 94, .92)
        if bar % 4 == 0 and sec != 2: note(6, t, r - 12, 3, 112); note(6, t + 2, r - 12, 1, 90)
        if bar % 8 == 0: crash(t)
        if bar % 8 == 7 and sec != 2:
            for k in range(6, 12): note(9, t + k, (50, 48, 47, 45, 43, 41)[k - 6], .8, 110)
    finish('LMRUN7', 64 * bar_len)

def picnic():
    """08 Busse Woods, Company Picnic. Bluegrass punk: banjo rolls, fiddle and harmonica
    trading the tune, a two-beat with a snare on every off-beat, birds in the breakdown."""
    song('Mandatory Fun', 176, [(105,102,40),(110,100,88),(32,112,64),(25,84,60),(22,90,74),(24,76,100),(123,70,64),(30,84,34)], 1.26)
    G = 43
    prog = [0, 0, 5, 5, 0, 0, 2, 2, 0, 0, 5, 5, 0, 7, 0, 0]       # G G C C G G D D ... G D G
    roll = [0, 4, 7, 12, 4, 7, 12, 16]                              # forward roll
    tune = ['12 - 14 - 16 - 19 - 16 - 14 - 12 - - -', '9 - 12 - 14 - 16 - 14 - - - - - - -',
            '12 - 14 - 16 - 19 - 21 - 19 - 16 - 14 -', '12 - - - 9 - 7 - 12 - - - - - - -']
    for bar in range(64):
        t = bar * 16; sec = bar // 16; r = G + prog[bar % 16]
        tri = (0, 4, 7)
        if sec == 2 and bar % 16 < 8:
            # Breakdown at the shelter: banjo alone, birds, a harmonica wail.
            for k in range(16): note(0, t + k, r + 12 + roll[k % 8], .9, 78)
            if bar % 4 == 0: note(6, t, 72, 6, 70); note(6, t + 9, 76, 4, 60)
            seq(4, t, '12 - - - - - - - 10 - 9 - 7 - - -' if bar % 2 == 0 else '. . . . 7 - 9 - 12 - - - - - - -', G + 12, 88, .95)
            continue
        # Bass on 1 and 3 (root, fifth), snare on the off-beats: the two-beat.
        note(2, t, r - 12, 3.5, 112); note(2, t + 8, r - 5, 3.5, 104)
        for k in (0, 8): note(9, t + k, 36, .8, 112)
        for k in (4, 12): note(9, t + k, 38, .8, 106)
        for k in range(0, 16, 2): note(9, t + k, 42, .5, 62)
        for k in range(16): note(0, t + k, r + 12 + roll[k % 8], .9, 84 if k % 4 == 0 else 70)
        for k in (4, 12):
            for iv in tri: note(5, t + k, r + 12 + iv, 1.5, 78)
        if sec in (1, 3):
            for k in (4, 12):
                for iv in (0, 7, 12): note(7, t + k, r + iv, 1.2, 86)
            for iv in tri: note(3, t, r + 24 + iv, 15, 50)
        if sec in (0, 3) or (sec == 2 and bar % 16 >= 8):
            seq(1, t, tune[bar % 4], G + 12, 100, .9)
        if sec == 1:
            seq(4, t, tune[(bar + 2) % 4], G + 12, 94, .9)
        if sec == 3 and bar % 2:
            seq(4, t, tune[bar % 4], G + 24, 80, .9)
        if bar % 8 == 0: crash(t)
        if bar % 16 == 15:
            for k in range(8, 16): note(9, t + k, 38, .5, 76 + k * 3)
    finish('LMRUN8', 64 * 16)

def corner_office():
    """09 Regional Office, Schaumburg. Doom metal on the thirtieth floor: church organ and
    choir over a crushing half-time C# phrygian riff, a hold-music interlude on marimba,
    and the helicopter coming in over the last section."""
    song('Corner Office', 92, [(30,104,30),(30,100,98),(34,116,64),(19,80,64),(52,76,64),(12,80,72),(14,84,48),(125,74,64)], 1.18)
    Cs = 37
    riff = ['0 - - . 0 . 1 - - . 0 . 4 - 3 -', '0 - - . 0 . 1 - - . 7 - 6 - 4 -',
            '0 - - . 0 . 1 - - . 0 . 4 - 3 -', '1 - - - 0 - - - -1 - - - -2 - - -']
    organ = [(0, 3, 7), (1, 5, 8), (0, 3, 7), (-2, 1, 5)]
    hold = ['12 - 16 - 19 - 16 - 14 - 12 - 11 - 12 -', '14 - 17 - 21 - 17 - 16 - 14 - 12 - - -']
    for bar in range(56):
        t = bar * 16; sec = bar // 8; ph = bar % 4
        if sec == 0 and bar < 4:
            # 6 AM, the building is empty: a lone organ and the clock bell.
            for iv in organ[ph]: note(3, t, Cs + 24 + iv, 16, 78)
            note(6, t, Cs + 36, 8, 84)
            continue
        if sec == 3:
            # Please hold. Your call is important to Regional.
            prog = [0, 5, -2, 7][ph]
            seq(5, t, hold[bar % 2], Cs + 12 + prog, 84, .8)
            for k in (0, 6, 8, 14):
                for iv in (0, 4, 7): note(4, t + k, Cs + 24 + prog + iv, 1.4, 44)
            note(9, t, 36, .8, 60); note(9, t + 8, 37, .8, 50)
            for k in range(0, 16, 4): note(9, t + k + 2, 42, .4, 40)
            if bar == 31:
                for k in range(8, 16): note(9, t + k, 38, .6, 80 + k * 3)
            continue
        for ch in (0, 1): seq(ch, t + .05 * ch, riff[ph], Cs, 110, .85, (0, 7, 12))
        seq(2, t, riff[ph], Cs - 12, 116, .9)
        drums(t, 1, kick='x..x..x...x..x..', snare='........X.......', hat='x...x...x...x...')
        if sec in (1, 2, 5, 6):
            for iv in organ[ph]: note(3, t, Cs + 24 + iv, 16, 70)
        if sec in (2, 4, 5, 6):
            for iv in organ[ph]: note(4, t, Cs + 36 + iv, 16, 64 if sec != 6 else 80)
        if sec in (4, 6) and ph == 0:
            note(6, t, Cs + 36, 10, 92)
        if sec == 6:
            # Rotor wash: the helicopter climbs in over the last eight bars.
            if bar % 4 == 0:
                note(7, t, 60, 64, 80 + (bar - 48) * 4)
            for k in range(0, 16, 2): note(9, t + k, 41 if k % 4 else 43, .5, 86)
        if bar % 8 == 0: crash(t)
        if bar % 8 == 7: fill(t, (43, 43, 41, 41))
    finish('LMRUN9', 56 * 16)

def inside_larrys_mind():
    """10 Inside Larry's Mind (secret). The whole of Chapter 1 heard through a bong:
    the Tempo radio, the Arizona trumpet call, the Elk Grove hook, the Woodfield muzak and
    the Rotary Fest calliope, slowed down, detuned on the pitch wheel and melted together."""
    song('Larry, Are You Up', 66, [(10,90,40),(95,74,64),(56,78,88),(4,70,52),(82,76,72),(38,104,64),(91,62,64),(11,68,96)], 1.3)
    E = 40
    def wobble(ch, t0, length, depth, rate=4.0):
        for k in range(int(length * 2)):
            bend(ch, t0 + k / 2, depth * math.sin(k / 2 / rate * 2 * math.pi))
    # The Tempo radio cue, as a music box, slowed and wobbling.
    radio = [(0, 76, 2.8), (3, 75, 1), (4, 76, 2), (6, 78, 1.9), (8, 80, 5.5), (14, 76, 1), (16, 68, 5), (22, 73, 1.7), (24, 71, 4), (29, 66, 1), (30, 68, 1.8)]
    call = ['12 - - - 13 - 16 - 15 - 13 - 12 - - -', '17 - 16 - 13 - 12 - - - - - - - - -']
    hook = ['12 - 15 - 17 . 15 12 - - 10 - 12 - - -', '19 - - - 22 - 21 - 19 - 17 - 14 - - -']
    muzak = ['19 - - - 17 - 15 - 14 - - - - - . .', '12 - 14 - 15 - 17 - 19 - - - - - - -']
    waltz = ['7 - - - 8 - 7 - - - 5 - 3 - - -', '2 - - - 0 - - - - - - - . . . .']
    sections = [('radio', 0, 4), ('call', 4, 8), ('hook', 8, 12), ('muzak', 12, 16), ('waltz', 16, 20), ('radio', 20, 24)]
    for name, b0, b1 in sections:
        for bar in range(b0, b1):
            t = bar * 16; k = bar - b0
            # Underneath everything: a slow heartbeat and a drone that never resolves.
            note(5, t, E - 12 + (0, 1, 0, -1)[k % 4], 16, 96)
            note(9, t, 36, .8, 96); note(9, t + 1.5, 36, .8, 70)
            note(9, t + 8, 36, .8, 90); note(9, t + 9.5, 36, .8, 64)
            for iv in (0, 3, 7, 10, 14): note(1, t, E + 12 + iv + (0, 1, 0, -1)[k % 4], 16, 52)
            if k % 2 == 0: note(9, t + 12, 49, 4, 58)
            if name == 'radio':
                for dt, n, du in radio:
                    if k * 8 <= dt < k * 8 + 8:
                        note(0, t + (dt - k * 8) * 2, n - 2, du * 2, 92)
                wobble(0, t, 16, .35, 6)
            elif name == 'call':
                seq(2, t, call[k % 2], E + 12, 88, .95)
                wobble(2, t, 16, .5, 3)
            elif name == 'hook':
                seq(4, t, hook[k % 2], E + 12, 90, .9)
                seq(7, t + 3, hook[k % 2], E + 24, 48, .9)
                wobble(4, t, 16, .4, 5)
            elif name == 'muzak':
                seq(3, t, muzak[k % 2], E + 12, 84, .95)
                seq(7, t, muzak[(k + 1) % 2], E + 19, 54, .95)
                wobble(3, t, 16, .6, 2)
            else:
                seq(0, t, waltz[k % 2], E + 24, 88, .95)
                seq(4, t + 2, waltz[k % 2], E + 12, 64, .95)
                wobble(0, t, 16, .5, 4)
                wobble(4, t, 16, -.5, 4)
    for ch in (0, 2, 3, 4): bend(ch, 24 * 16 - 1, 0)
    finish('LMRUN10', 24 * 16)

def chapter_two():
    gate_c17()
    kickoff_keynote()
    joust()
    picnic()
    corner_office()
    inside_larrys_mind()


intro()
kiln_teeth()
higgins_after_dark()
closing_time()
last_ride()
chapter_two()


def after_hours():
    # Title, tempo, lead/backing/bass instruments, tonic, minor-mode
    # progression, rhythmic hook, percussion pattern. One theme per stop.
    tunes = [
        ('Wacker at 3 AM',148,30,81,38,38,[0,0,1,7], '0 0 . 12 . 7 0 - 0 . 3 - 1 . 0 .',0),
        ('Marked Down',108,11,4,36,41,[0,5,10,7], '3 - . 7 12 . 10 - . 7 . 3 5 - - .',1),
        ('Last Transfer',164,56,27,33,36,[0,3,5,1], '0 . 0 7 . 3 - . 0 . 0 7 . 5 - .',2),
        ('Pier Pressure',128,17,12,35,40,[0,8,3,10], '12 - 7 . 8 - 7 . 5 7 10 . 7 - - .',1),
        ('Your Call Is Important',117,61,48,38,37,[0,1,0,8], '7 - 7 - . . 8 . 7 - 7 - . . 3 .',0),
        ('Xerox Limbo',92,98,7,39,43,[0,0,5,3], '7 . 5 . 3 2 . . 0 - - . 1 . 2 .',3),
        ('The Alumni Fund',137,29,18,34,38,[0,10,8,5], '0 - 7 12 . 10 - . 7 - . 5 3 5 7 .',2),
        ('Lane Thirteen',118,66,26,36,40,[0,0,5,10], '. 3 5 . 6 7 - . 10 . 7 5 . 3 - .',1),
        ('Intermission in Hell',102,54,49,43,36,[0,6,1,8], '0 - - 1 . 7 - - 6 - 3 - 1 - - .',3),
        ('The Long Cut',158,29,62,38,41,[0,5,3,10], '0 12 0 . 7 . 5 . 0 12 0 . 3 5 7 .',0),
        ('Covering Sunday',84,4,89,32,38,[0,8,3,5], '12 - . 10 7 - - . 3 - 5 - 2 - - .',3),
        ('Tracking',134,80,10,39,37,[0,3,8,7], '0 3 7 12 15 . 10 . 0 3 7 12 14 . 12 .',1),
        ('Grease Trap',141,30,17,33,40,[0,5,0,8], '0 . 3 . 5 6 7 . 12 - 10 . 7 . 3 .',2),
        ('Three Day Rental',122,81,89,38,38,[0,8,3,5], '0 7 . 12 10 - 7 . 3 5 . 7 0 - . .',1),
        ('Last Call',176,29,30,34,40,[0,0,3,5], '0 0 . 12 0 0 7 . 10 10 . 7 3 5 3 .',0),
        ('Drive Time',150,62,81,39,36,[0,1,5,8], '12 - 12 11 7 . 0 1 0 . 7 6 3 - 1 .',2),
        ('Love on Tape',115,88,4,35,41,[0,7,8,3], '7 - 5 . 3 - - 0 . . 3 7 10 - 12 .',1),
        ('Quarter Eater',170,80,81,38,40,[0,8,10,3], '0 0 12 . 7 10 . 12 0 0 15 . 14 12 7 .',2)
    ]
    for i,(title,bpm,lead,pad,low,key,changes,riff,style) in enumerate(tunes,11):
        song(title,bpm,[(lead,91,55),(pad,68,82),(low,104,65),(80 if i==28 else 11,66,36),(48,58,100)])
        for bar in range(32):
            block,b=divmod(bar,8)
            t=16*bar
            r=key+changes[(b+(1 if block==2 else 0))%4]
            sparse=block==2 and b<4
            if bar%8==0:crash(t)
            if not sparse:
                drums(t,1,kick=('x..x..x.x.x...x.','x.....x..x...x..','x.x...x.x..x..x.','xx......x.x.....')[style],
                      snare='....x.......x...' if style!=3 else '........x.......',
                      hat='x.x.x.x.x.x.x.x.' if style!=1 else 'x..xx..xx..xx..x',open_hat='......x.......x.' if b%2 else '')
            else: note(9,t,36,1,93)
            if b==7:fill(t)
            seq(2,t,('0 0 . 0 7 0 . 0 0 . 12 0 7 . 0 .','0 - . 12 . 7 0 . . 3 - . 5 7 . 12','0 . 7 . 0 7 12 . 0 . 7 . 0 7 12 .','0 - - . . 12 . . 0 - - . 7 - . .')[style],r,97)
            seq(1,t,'0 - - - . . 0 . . . 0 - . . 0 .' if style!=3 else '0 - - - - - - - - - - - - - - -',r+12,72,chord=(0,3,7))
            if block==1 or block==3:
                note(4,t,r+19,15,62)
                seq(3,t,'. . . . 3 . 7 . 12 - . . 10 . 7 .',r+24,70)
            phrase=riff if b%4!=3 else '7 . 10 . 7 5 3 . 0 - - - . . . .'
            seq(0,t,phrase,r+(12 if sparse else 24),83 if sparse else 99)
        finish('LMPIERST' if i==28 else 'LMRUN%d'%i,32*16)

after_hours()
