#!/usr/bin/env python3
"""Model the plucked instruments that have no free recording (TN7): mandolin, koto, shamisen.

python3 tools/lib/model-tones.py <tones dir> [id,id,...]

No recording is used. Each note is a string model (a delay line as long as one period, a loss filter that
damps high partials faster, an allpass for the fraction of a sample), plucked by a short pulse at a point
on the string, then sent through a body: a few resonances plus a short noisy wooden or skin response.
  mandolin  two strings per note 5 cents apart, plectrum near the bridge, small wooden body, rings 1 to 2.5 s
  koto      one long string plucked very near the bridge with a pick, the pitch settles from a few cents sharp, rings 2 to 4.5 s
  shamisen  the string buzzes against the neck (sawari: it is clipped on one side inside the loop),
            the plectrum also hits the skin (a short low thump), skin body, rings 0.8 to 1.8 s
Writes <dir>/<id>/<note>.ogg (mono, 44.1 kHz, peak -3 dB) and rows in <dir>/index.json like tones.py does,
with `modelled: true`, licence CC0-1.0 (made here, nothing to credit) and `src` naming this file.
All three are `rough: true` with `heard`: the listening model called each synthetic, none was named as a plucked string. A song does not use a rough tone.
Prints cents and `low` per note, measured the way tones.py measures them. A note more than 5 cents off is moved by resampling."""
import sys, os, json, subprocess, hashlib, tempfile
import numpy as np, soundfile as sf
from scipy.signal import lfilter, resample_poly, fftconvolve, butter
from fractions import Fraction

RATE = 44100
SHARP = ['C', 'Cs', 'D', 'Ds', 'E', 'F', 'Fs', 'G', 'Gs', 'A', 'As', 'B']
name = lambda m: f"{SHARP[m % 12]}{m // 12 - 1}"
hz_of = lambda m: 440 * 2 ** ((m - 69) / 12)

INST = {  # range (midi), t60 of the fundamental at the lowest and highest note (s), damping of highs, pluck point, pulse width (ms)
    'mandolin': dict(lo=55, hi=88, t60=(2.6, 1.0), bright=(0.16, 0.06), pos=0.14, pulse=0.45, strings=(-2.5, 2.5), sec=2.6,
                     body=[(290, 18, 0.9), (410, 22, 0.7), (620, 25, 0.5), (980, 30, 0.35), (2400, 12, 0.25)], wood=(0.030, 300, 5000, 0.35)),
    'koto': dict(lo=48, hi=84, t60=(5.0, 2.0), bright=(0.09, 0.035), pos=0.07, pulse=0.3, strings=(0,), sec=4.5, glide=9,
                 body=[(170, 14, 0.8), (265, 16, 0.7), (420, 20, 0.45), (760, 22, 0.3), (3100, 9, 0.3)], wood=(0.060, 150, 7000, 0.3)),
    'shamisen': dict(lo=48, hi=81, t60=(1.9, 0.8), bright=(0.10, 0.04), pos=0.10, pulse=0.3, strings=(0,), sec=1.9, buzz=0.33, thump=0.5,
                     body=[(330, 9, 1.0), (520, 10, 0.8), (810, 12, 0.6), (1250, 12, 0.4), (2100, 10, 0.3)], wood=(0.018, 250, 6000, 0.45)),
}

HEARD = {  # the listening model on an eight-note phrase, not told what it was (round 2 of 4)
    'mandolin': 'synthesizer, a bright bell-like or FM patch; second guess digital electric piano or celesta; synthetic; not retro; clean',
    'koto': 'synth bell, digital celesta or glockenspiel; second guess FM electric piano; synthetic; not retro; clean',
    'shamisen': 'square-wave or pulse-wave synthesizer; second guess digital electric piano; synthetic; retro; clean',
}

def string(hz, sec, t60, b, pos, pulse_ms, rng, buzz=0.0, glide=0.0):
    """One string. Loop: delay N, 3-tap loss filter g*[b, 1-2b, b] (exactly one sample late), allpass for the fraction."""
    n = int(sec * RATE); period = RATE / hz
    g = 10 ** (-3 / (t60 * hz)) / (1 - 2 * b + 2 * b * np.cos(2 * np.pi / period))  # the fundamental falls 60 dB in t60
    g = min(g, 0.99995)
    total = period - 1.0                       # the loss filter takes one sample
    N = int(total - 0.1); d = total - N        # d in 0.1 .. 1.1
    C = (1 - d) / (1 + d)
    # the pluck: one period of noise, smoothed by the plectrum's width, minus itself one pluck-point later (the comb a pluck point makes).
    # Four rounds were heard (TN7). 1: a clean pulse pair, heard as a square-wave chiptune. 2: this one, heard as an FM bell or electric piano,
    # not retro (mandolin, koto). 3: a plectrum click and more room, retro again. 4: a pulse tilted 6 dB per octave with the string louder
    # than the body, so the fundamental led as on a recorded guitar: heard as a square-wave lead. Round 2 is kept.
    w = max(3, int(pulse_ms / 1000 * RATE)); win = np.hanning(w + 2)[1:-1]; win /= win.sum()
    burst = np.convolve(rng.standard_normal(int(period) + w), win, 'same')[:int(period)]
    burst *= np.hanning(len(burst) + 2)[1:-1] ** 0.3; burst /= np.abs(burst).max()
    k = max(1, int(round(pos * period)))
    exc = np.zeros(n); exc[:len(burst)] += burst; exc[k:k + len(burst)] -= burst * 0.9
    line = np.zeros(N + 2); ptr = 0; out = np.zeros(n)
    x1 = x2 = 0.0; ap_x = ap_y = 0.0; thr = buzz
    for i in range(n):
        v = line[ptr]                          # the sample one loop ago
        f = g * (b * v + (1 - 2 * b) * x1 + b * x2); x2 = x1; x1 = v
        y = C * f + ap_x - C * ap_y; ap_x = f; ap_y = y
        y += exc[i]
        if buzz and y > thr: y = thr + (y - thr) * 0.25   # the string meets the neck on one side only
        line[ptr] = y; out[i] = y
        ptr += 1
        if ptr >= N: ptr = 0
    if glide:                                   # a hard pluck stretches the string: it starts sharp and settles
        t = np.arange(n) / RATE; ratio = 2 ** (glide * np.exp(-t / 0.12) / 1200)
        src = np.cumsum(ratio) - ratio[0]; src = src[src < n - 1]
        out = np.interp(src, np.arange(n), out)
    return out

def body(x, modes, wood, rng):
    y = 0.35 * x
    for f, q, a in modes:                       # each resonance: a two-pole band filter
        w0 = 2 * np.pi * f / RATE; al = np.sin(w0) / (2 * q)
        y = y + a * 0.5 * lfilter([al, 0, -al], [1 + al, -2 * np.cos(w0), 1 - al], x)
    tau, lo, hi, mix = wood                     # the rest of the box: band-limited noise that dies in tau seconds
    m = int(tau * 6 * RATE); ir = rng.standard_normal(m) * np.exp(-np.arange(m) / (tau * RATE))
    bb, aa = butter(2, [lo / (RATE / 2), hi / (RATE / 2)], 'band'); ir = lfilter(bb, aa, ir); ir /= np.sqrt((ir ** 2).sum())
    return y + mix * fftconvolve(x, ir)[:len(x)]

def room(x, rng, sec=0.35, mix=0.16):
    """A small room, baked in: a recorded tone has one, and a modelled tone without it was heard as a synthesizer."""
    m = int(sec * RATE); t = np.arange(m) / RATE; ir = rng.standard_normal(m) * np.exp(-t * 6.9 / sec); ir[:int(0.004 * RATE)] = 0
    bb, aa = butter(2, [200 / (RATE / 2), 6000 / (RATE / 2)], 'band'); ir = lfilter(bb, aa, ir); ir /= np.sqrt((ir ** 2).sum())
    return x + mix * fftconvolve(x, ir)[:len(x)]

def pitch(x, want):
    seg = x[int(RATE * 0.1):int(RATE * 0.6)]; seg = seg - seg.mean(); n = 1 << (2 * len(seg) - 1).bit_length()
    ac = np.fft.irfft(np.abs(np.fft.rfft(seg, n)) ** 2)
    lo, hi = int(RATE / (want * 1.122)), int(RATE / (want / 1.122)) + 1
    k = lo + int(ac[lo:hi].argmax()); a, b, c = ac[k - 1], ac[k], ac[k + 1]
    k += 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) else 0
    return RATE / k

def low_of(x, want):
    seg = x[int(RATE * 0.05):int(RATE * 1.0)]; sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / RATE)
    k = int(np.argmax((sp > sp.max() * 10 ** (-25 / 20)) & (fr > want * 0.4))); k += int(np.argmax(sp[k:k + int(want * 0.2 / fr[1]) + 2]))
    return round(float(fr[k] / want), 2)

def note(iid, m):
    P = INST[iid]; u = (m - P['lo']) / (P['hi'] - P['lo']); mix = lambda ab: ab[0] + (ab[1] - ab[0]) * u
    rng = np.random.default_rng(1000 + m); hz = hz_of(m); x = 0
    for j, c in enumerate(P['strings']):
        late = int(j * (0.006 + 0.004 * rng.random()) * RATE)   # the plectrum reaches the second string of a pair a little later
        x = x + np.r_[np.zeros(late), string(hz * 2 ** (c / 1200), P['sec'], mix(P['t60']) * (1 + 0.06 * rng.standard_normal()), mix(P['bright']),
                       P['pos'] * (1 + 0.1 * rng.standard_normal()), P['pulse'], rng, P.get('buzz', 0), P.get('glide', 0))][:int(P['sec'] * RATE)]
    if P.get('thump'):                          # the plectrum lands on the skin
        n = int(0.09 * RATE); t = np.arange(n) / RATE
        th = np.sin(2 * np.pi * 150 * t * (1 + 0.6 * np.exp(-t / 0.01))) * np.exp(-t / 0.018) + 0.5 * rng.standard_normal(n) * np.exp(-t / 0.004)
        x[:n] += P['thump'] * np.abs(x).max() * th
    x = body(x, P['body'], P['wood'], rng)
    x = room(x, rng)
    c0 = 1200 * np.log2(pitch(x, hz) / hz)
    if abs(c0) > 5:                             # the loss filter and the buzz pull the pitch a little: put it back
        fr = Fraction(2 ** (c0 / 1200)).limit_denominator(2000); x = resample_poly(x, fr.numerator, fr.denominator)
    tail = np.abs(x) > np.abs(x).max() * 0.001; x = x[:len(x) - int(np.argmax(tail[::-1]))]
    f = int(RATE * 0.15); x[-f:] *= np.linspace(1, 0, f) ** 2; x[:16] *= np.linspace(0, 1, 16)
    return x * 10 ** (-3 / 20) / np.abs(x).max()

if __name__ == '__main__':
    out = sys.argv[1]; ids = sys.argv[2].split(',') if len(sys.argv) > 2 else list(INST)
    rows = [r for r in json.load(open(f'{out}/index.json')) if r['inst'] not in ids]
    tmp = tempfile.mkdtemp()
    for iid in ids:
        P = INST[iid]; os.makedirs(f'{out}/{iid}', exist_ok=True)
        ms = list(range(P['lo'], P['hi'] + 1, 3))
        for m in ms:
            x = note(iid, m); wav = f'{tmp}/o.wav'; sf.write(wav, x, RATE, subtype='PCM_16'); file = f'{iid}/{name(m)}.ogg'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libvorbis', '-q:a', '5', f'{out}/{file}'], check=True)
            b = open(f'{out}/{file}', 'rb').read(); cents = round(1200 * np.log2(pitch(x, hz_of(m)) / hz_of(m))); low = low_of(x, hz_of(m))
            rows.append({'id': f'{iid}/{name(m)}', 'inst': iid, 'note': name(m), 'midi': m, 'file': file, 'sec': round(len(x) / RATE, 2), 'cents': cents, 'low': low,
                         'faded': False, 'bytes': len(b), 'sha': hashlib.sha1(b).hexdigest()[:10], 'src': 'modelled:model-tones.py', 'licence': 'CC0-1.0', 'modelled': True, 'rough': True, 'heard': HEARD[iid]})
            print(f"{iid:9} {name(m):4} {len(x)/RATE:5.2f} s  pitch {cents:>4} cents  low {low:4.2f}  {len(b)//1024} KB")
    rows.sort(key=lambda r: (r['inst'], r['midi']))
    open(f'{out}/index.json', 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
