#!/usr/bin/env python3
"""Cut one instrument's tones from a CC0 sample repo into the tone set format.

python3 tools/lib/tones.py <tree.json> <owner/repo> <commit> <id> <out dir> '<path regex>' [--max 6] [--step 3] [--kind pitched|oneshot] [--octave 1] [--name-by-pitch]

<tree.json> is the saved answer of GET /repos/<owner/repo>/git/trees/<commit>?recursive=1.
The regex is matched against each path and must have a group named `note` (C#4, Db4, A0).
Only the chosen files are fetched (raw.githubusercontent.com), never the whole repo.
Per note: mono, 44.1 kHz, leading silence cut, at most --max seconds with a 0.25 s fade out,
peak -3 dB, ogg. Writes <out>/<id>/<note>.ogg and one line per tone in <out>/index.json.
Prints per note: pitch found against the name (cents), `low` (lowest strong partial divided by the
named pitch), length, bytes. The cents check cannot see an octave error. If `low` is 2.0 on nearly every
note, the source names notes an octave low: run again with --octave 1 (VCSL does this for the upright,
harpsichord and mallets). A weak fundamental (bass piano, bells) also gives 2 or more: look at the whole column.
Drums and other unpitched hits: --kind oneshot, and the regex has a group named `hit` instead of `note`
(snare-v5, crash-ff); every matched file is kept as <id>/<hit>.ogg, `midi` is its order, no pitch check.
Each cut is set to peak -3 dB, so a one-shot's row also carries `level`: the peak of the source file in dB. Layers of one drum
recorded in one session keep their loudness relation through it (play a hit at `level` minus the loudest layer's `level`).
Pitched files whose names carry no note (VCSL `Timpani 2`: Timpani3B_hit_v3): --name-by-pitch, regex group `hit`;
every matched file is fetched, its pitch measured (the lowest strong partial with a fifth above it: a kettledrum's loudest partial is often that fifth) and it is named by the
nearest note; `cents` is then the distance to that note, not a check of a name. Prints the table hit -> Hz -> note.
File names with no octave or no note (freepats `finger/E.flac`), or a source that is out of tune and says so in its sfz:
--sfz '<path of the sfz in the repo>'. The note of each matched file is then the region's `pitch_keycenter` (or `key`),
the regex needs no group (a keycenter written as a name, `c2`, is read too: c4 is 60), and the region's `tune` (cents) is baked in by resampling, so `cents` is read after the correction.
A region's `loop_start` and `loop_end` are carried into `loop` (moved by the retune and the trim) with `seam` measured the same way.
An instrument that was itself off the note when recorded, with no `tune` in its sfz (a banjo half a semitone sharp):
--fix-tune 10 moves every tone measured more than 10 cents off by that amount (resampling) and writes `tuned` (cents moved) in its row;
`cents` is read after the move. Not for bells and tines, which keep their own tuning (--step 1 and the measured cents instead).

A source released another way (the Unlicense): --licence Unlicense writes that in each row instead of CC0-1.0.
A source that asks for credit (CC BY): --licence CC-BY-4.0 --credit '<the line its owner asks for>' writes `credit` in each row;
`python3 tones.py --credits <out dir>` then writes CREDITS.md (one block per source, licence, credit line, instruments) from the index.
An sfz that names samples through `default_path` or `$EXT`: --sample-dir '<folder of the samples in the repo>' and --ext flac.
Samples that are not in the git tree (a release zip): unpack them, --local <folder>; <tree.json> is then ignored and
the folder is walked instead (`src` still names repo and commit: say in the README which release the files came from).
A tone whose loudest second sits off centre (an amplifier pushed hard) is high-passed at 20 Hz; the line `dc ... removed` says when.

Loop points for sustained tones:  python3 tools/lib/tones.py --loop <out dir> <id,id,...>
Per tone at least 3 s long: tries 8 starts between 1.0 and 2.0 s, for each the end 0.8 to 1.6 s later whose next
1024 samples match the start's best; keeps the best pair. Writes `loop: [start, end]` (samples at 44.1 kHz) and
`seam` (difference of the two windows over their level; under 0.15 is clean, over 0.3 is heard) in index.json.
With --long (sections, organ: tones whose waveform never repeats) the loop is as long as the recording allows,
start 0.8 to 1.2 s, end in the last half second before the fade: a short loop there repeats one swell of the players."""
import sys, re, json, os, subprocess, hashlib, urllib.request, urllib.parse, tempfile
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

def find_loop(x, rate, w=1024, long=False):
    best = None
    for s in (np.linspace(0.8, 1.2, 9) if long else np.linspace(1.0, 2.0, 8)):
        s = int(s * rate); a = x[s:s + w]
        end = len(x) - int(0.3 * rate) - w  # the cut's fade starts after this
        lo, hi = (max(s + int(1.6 * rate), end - int(0.5 * rate)), end) if long else (s + int(0.8 * rate), min(s + int(1.6 * rate), end))
        if hi - lo < rate * 0.2: continue
        seg = x[lo:hi + w]; c = np.cumsum(np.r_[0, seg ** 2])
        err = (c[w:] - c[:-w]) - 2 * np.correlate(seg, a, 'valid') + (a ** 2).sum()
        k = int(err.argmin()); seam = float(np.sqrt(max(err[k], 0) / max((a ** 2).sum(), 1e-12)))
        if best is None or seam < best[2]: best = (s, lo + k, seam)
    return best

if '--credits' in sys.argv:
    out = sys.argv[sys.argv.index('--credits') + 1]; rows = json.load(open(f'{out}/index.json')); by = {}
    for r in rows: by.setdefault((r['src'].split(':')[0], r['licence'], r.get('credit', '')), set()).add(r['inst'])
    L = ['# Credits', '', 'Every tone, by source. Made by `tones.py --credits` from `index.json`: do not edit by hand.',
         'CC0 and Unlicense sources ask for nothing; they are named here anyway. **CC BY sources must be credited by anything that ships their tones**: copy the credit line.', '']
    for (src, lic, credit), insts in sorted(by.items(), key=lambda kv: (kv[0][1] in ('CC0-1.0', 'Unlicense'), kv[0][0])):
        L += [f'## `{src}`', '', f'Licence: {lic}', '']
        if credit: L += [f'Credit: {credit}', '']
        L += ['Instruments: ' + ', '.join(f'`{i}`' for i in sorted(insts)), '']
    open(f'{out}/CREDITS.md', 'w').write('\n'.join(L)); print(len(by), 'sources')
    sys.exit()

if '--loop' in sys.argv:
    out, ids = [a for a in sys.argv[2:] if not a.startswith('--')][0], [a for a in sys.argv[2:] if not a.startswith('--')][1].split(',')
    rows = json.load(open(f'{out}/index.json'))
    for r in rows:
        if r['inst'] not in ids or r['sec'] < 3: continue
        x, rate = sf.read(f"{out}/{r['file']}"); b = find_loop(x, rate, long='--long' in sys.argv)
        if not b: continue
        r['loop'], r['seam'] = [b[0], b[1]], round(b[2], 3)
        print(f"{r['id']:24} loop {b[0]/rate:.3f}-{b[1]/rate:.3f} s  seam {b[2]:.3f}")
    open(f'{out}/index.json', 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
    sys.exit()

opt = lambda k, d: (sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d)
VALUED = ('--max', '--step', '--kind', '--octave', '--fix-tune', '--sfz', '--licence', '--credit', '--sample-dir', '--ext', '--local')
args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith('--') and sys.argv[i - 1] not in VALUED]
LOCAL = opt('--local', None)
tree, repo, commit, iid, out, rx = args[:6]
MAX, STEP, KIND = float(opt('--max', 6)), int(opt('--step', 3)), opt('--kind', 'pitched')
FIX = float(opt('--fix-tune', 0)); OCT = 12 * int(opt('--octave', 0)); NAMEBY = '--name-by-pitch' in sys.argv
NAMES = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
SHARP = ['C', 'Cs', 'D', 'Ds', 'E', 'F', 'Fs', 'G', 'Gs', 'A', 'As', 'B']

def midi(n):
    m = re.fullmatch(r'([A-Ga-g])([#sb]?)(-?\d)', n)
    return 12 * (int(m.group(3)) + 1) + NAMES[m.group(1).upper()] + {'#': 1, 's': 1, 'b': -1, '': 0}[m.group(2)]
name = lambda m: f"{SHARP[m % 12]}{m // 12 - 1}"   # file-safe: Cs4, not C#4

def pitch(x, rate, want):
    """Strongest autocorrelation lag within 2 semitones of the named note, 0.1-0.6 s in."""
    seg = x[int(rate * 0.1):int(rate * 0.6)]
    if len(seg) < rate * 0.2: return None
    seg = seg - seg.mean(); n = 1 << (2 * len(seg) - 1).bit_length()
    ac = np.fft.irfft(np.abs(np.fft.rfft(seg, n)) ** 2)
    lo, hi = int(rate / (want * 1.122)), int(rate / (want / 1.122)) + 1
    if lo < 2 or hi >= len(ac) - 1: return None
    k = lo + int(ac[lo:hi].argmax()); a, b, c = ac[k - 1], ac[k], ac[k + 1]
    k += 0.5 * (a - c) / (a - 2 * b + c) if (a - 2 * b + c) else 0
    return rate / k

def load(src):
    raw = f'{tmp}/in.wav'
    if LOCAL: raw = os.path.join(LOCAL, src)
    else: urllib.request.urlretrieve(f'https://raw.githubusercontent.com/{repo}/{commit}/' + urllib.parse.quote(src), raw)
    x, rate = sf.read(raw, always_2d=True); x = x.mean(axis=1)
    load.rate = rate   # the file's own rate: sfz loop points count in it
    return resample_poly(x, 44100, rate) if rate != 44100 else x

def free_pitch(x, rate=44100):
    """Kettledrum pitch: the lowest strong partial (45 to 700 Hz) that has another one a fifth above it (1.42 to 1.62).
    The loudest partial is often that fifth, and autocorrelation lands on it or on a beat. None when no such pair."""
    from scipy.signal import find_peaks
    env = np.abs(x); x = x[int(np.argmax(env > env.max() * 0.02)):]
    seg = x[int(rate * 0.1):int(rate * 1.1)]; n = 1 << 18
    sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), n)); fr = np.fft.rfftfreq(n, 1 / rate)
    sel = (fr > 45) & (fr < 700); sp, fr = sp[sel], fr[sel]
    pk = find_peaks(sp, height=sp.max() * 0.12, distance=int(6 / (rate / n)))[0]
    for k in pk:
        if any(1.42 < fr[j] / fr[k] < 1.62 for j in pk): return float(fr[k])
    return None

tmp = tempfile.mkdtemp()
found, hits, keys = {}, {}, {}
SFZ = opt('--sfz', None)
if SFZ:
    txt = urllib.request.urlopen(f'https://raw.githubusercontent.com/{repo}/{commit}/' + urllib.parse.quote(SFZ)).read().decode('utf8', 'replace')
    for reg in txt.split('<region>')[1:]:
        reg = reg.split('<group>')[0]
        sm = re.search(r'sample=([^\r\n]+?)(?=\s+[a-z_0-9]+=|\s*[\r\n]|\s*$)', reg)
        km = re.search(r'pitch_keycenter=(\d+|[A-Ga-g][#b]?-?\d)', reg) or re.search(r'(?<![a-z])key=(\d+|[A-Ga-g][#b]?-?\d)', reg)
        tm = re.search(r'(?<![a-z_])tune=(-?\d+)', reg)
        lm = re.search(r'loop_start=(\d+)\s+loop_end=(\d+)', reg)
        if sm and km: keys[os.path.normpath(os.path.join(opt('--sample-dir', os.path.dirname(SFZ)), sm.group(1).replace('\\', '/').replace('$EXT', opt('--ext', 'flac'))))] = (int(km.group(1)) if km.group(1).isdigit() else midi(km.group(1)), int(tm.group(1)) if tm else 0, [int(lm.group(1)), int(lm.group(2))] if lm else None)

def retune(x, cents):
    """The sfz plays this file `cents` away from its recorded pitch: do the same once, here."""
    from fractions import Fraction
    fr = Fraction(2 ** (-cents / 1200)).limit_denominator(2000)
    return resample_poly(x, fr.numerator, fr.denominator)
TREE = [{'type': 'blob', 'path': os.path.relpath(os.path.join(d, f), LOCAL)} for d, _, fs in os.walk(LOCAL) for f in sorted(fs)] if LOCAL else json.load(open(tree))['tree']
for t in TREE:
    m = re.search(rx, t['path'])
    if t['type'] == 'blob' and m and (KIND == 'oneshot' or NAMEBY): hits[m.group('hit')] = t['path']
    elif t['type'] == 'blob' and m and SFZ:
        if t['path'] in keys: found.setdefault(keys[t['path']][0] + OCT, t['path'])
    elif t['type'] == 'blob' and m: found.setdefault(midi(m.group('note')) + OCT, t['path'])
if NAMEBY:
    best = {}
    for h in sorted(hits):
        hz = free_pitch(load(hits[h]))
        if not hz: print(f"{h:14} no clear pitch, left out"); continue
        mf = 69 + 12 * np.log2(hz / 440); n = int(round(mf)); off = abs(mf - n)
        print(f"{h:14} {hz:7.1f} Hz  {name(n)} {round(100 * (mf - n)):+d}")
        if n not in best or off < best[n]: best[n] = off; found[n] = hits[h]
elif KIND == 'oneshot':
    order = sorted(hits); found = {i: hits[h] for i, h in enumerate(order)}; STEP = 1
    name = lambda i: re.sub(r'[^A-Za-z0-9]+', '-', order[i]).strip('-').lower()
notes = sorted(found)
if not notes: sys.exit('no file matched')
pick = []
for target in range(notes[0], notes[-1] + 1, STEP):   # nearest recorded note to each step
    n = min(notes, key=lambda v: abs(v - target))
    if n not in pick: pick.append(n)
if notes[-1] not in pick and notes[-1] - pick[-1] > 1: pick.append(notes[-1])

os.makedirs(f'{out}/{iid}', exist_ok=True)
idx_path = f'{out}/index.json'
old = [l for l in open(idx_path).read().splitlines()[1:-1]] if os.path.exists(idx_path) else []
rows = [json.loads(l.rstrip(',')) for l in old if l.strip()]
rows = [r for r in rows if r['inst'] != iid]
for n in pick:
    src = found[n]
    x, rate = load(src), 44100; n0 = len(x)
    level = round(float(20 * np.log10(max(np.abs(x).max(), 1e-9))), 1)   # the source's own peak: every cut is set to -3 dB, so this keeps how loud the hit was
    if keys.get(src, (0, 0))[1]: x = retune(x, keys[src][1])
    grow = len(x) / n0 * 44100 / load.rate   # the sfz counts loop points in the file's own samples, at the file's own rate
    k0 = int(np.argmax(np.abs(x))); dc = float(x[k0:k0 + 44100].mean() / max(np.abs(x).max(), 1e-9))   # the loudest second: the offset fades with the note
    if abs(dc) > 0.01:   # an amplifier pushed hard leaves the wave off centre while it is loud: 20 Hz high-pass, both ways so nothing moves in time
        from scipy.signal import butter, sosfiltfilt
        x = sosfiltfilt(butter(2, 20, 'hp', fs=rate, output='sos'), x); print(f"      dc {dc:+.3f} of peak removed")
    env = np.abs(x); start = int(np.argmax(env > env.max() * 0.02)); x = x[max(0, start - 64):]
    lp = keys.get(src, (0, 0, None))[2]
    lp = [int(round(v * grow)) - max(0, start - 64) for v in lp] if lp else None
    if lp and 0 < lp[0] < lp[1] <= len(x):   # a loop that ends at the file's end: add 0.3 s of its next turn, so the fade falls after it
        x = np.r_[x[:lp[1]], x[lp[0]:lp[0] + int(0.3 * rate)]]
    else: lp = None
    tuned = None
    if FIX and KIND == 'pitched' and not NAMEBY:   # the instrument itself was off the note when recorded: move it by what is measured
        hz0 = pitch(x, rate, 440 * 2 ** ((n - 69) / 12))
        c0 = 1200 * np.log2(hz0 / (440 * 2 ** ((n - 69) / 12))) if hz0 else 0
        if abs(c0) > FIX: x = retune(x, -c0); tuned = round(-c0)
    cut = len(x) > MAX * rate
    if cut: x = x[:int(MAX * rate)]
    tail = np.abs(x) > np.abs(x).max() * 0.001   # drop the silent end
    x = x[:len(x) - int(np.argmax(tail[::-1]))]
    f = int(rate * 0.25) if cut else int(rate * 0.02)
    f = min(f, len(x)); x[-f:] *= np.linspace(1, 0, f)
    x[:32] *= np.linspace(0, 1, 32)
    x *= 10 ** (-3 / 20) / np.abs(x).max()
    wav = f'{tmp}/out.wav'; sf.write(wav, x, rate, subtype='PCM_16')
    file = f'{iid}/{name(n)}.ogg'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-c:a', 'libvorbis', '-q:a', '5', f'{out}/{file}'], check=True)
    want = 440 * 2 ** ((n - 69) / 12)
    hz = (free_pitch(x) if NAMEBY else pitch(x, rate, want)) if KIND == 'pitched' else None
    cents = round(1200 * np.log2(hz / want)) if hz else None
    seg = x[int(rate * 0.05):int(rate * 1.0)]; sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / rate)
    k = int(np.argmax((sp > sp.max() * 10 ** (-25 / 20)) & (fr > want * 0.4))); k += int(np.argmax(sp[k:k + int(want * 0.2 / fr[1]) + 2]))
    low = round(float(fr[k] / want), 2)
    b = open(f'{out}/{file}', 'rb').read()
    rows.append({'id': f'{iid}/{name(n)}', 'inst': iid, 'note': name(n), 'midi': n, 'file': file, 'sec': round(len(x) / rate, 2),
                 'cents': cents, 'low': low, 'faded': cut, 'bytes': len(b), 'sha': hashlib.sha1(b).hexdigest()[:10],
                 'src': f'{repo}@{commit[:7]}:{src}', 'licence': opt('--licence', 'CC0-1.0')})
    if opt('--credit', None): rows[-1]['credit'] = opt('--credit', None)
    if tuned: rows[-1]['tuned'] = tuned
    if KIND == 'oneshot': rows[-1]['level'] = level
    if lp and lp[0] > 1024 and lp[1] < len(x):   # seam: the 1024 samples before each point, as the jump joins them
        a, b2 = x[lp[0] - 1024:lp[0]], x[lp[1] - 1024:lp[1]]
        rows[-1]['loop'], rows[-1]['seam'] = lp, round(float(np.sqrt(((a - b2) ** 2).sum() / max((a ** 2).sum(), 1e-12))), 3)
        print(f"      loop {lp[0]/rate:.3f}-{lp[1]/rate:.3f} s  seam {rows[-1]['seam']}")
    print(f"{name(n):5} {'tuned %+d' % tuned if tuned else '':9} {len(x)/rate:5.2f} s  {'faded' if cut else 'whole'}  pitch {cents if cents is not None else '?':>4} cents  low {low:4.2f}  {len(b)//1024} KB")
rows.sort(key=lambda r: (r['inst'], r['midi']))
open(idx_path, 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
mine = [r for r in rows if r['inst'] == iid]
print(f"{iid}: {len(mine)} tones, {sum(r['bytes'] for r in mine)//1024} KB, {notes[0]}-{notes[-1]} midi, {len(notes)} recorded")
