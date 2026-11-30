#!/usr/bin/env python3
"""Cut one instrument's tones from a CC0 sample repo into the tone set format.

python3 tools/lib/tones.py <tree.json> <owner/repo> <commit> <id> <out dir> '<path regex>' [--max 6] [--step 3] [--kind pitched|oneshot] [--octave 1]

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

Loop points for sustained tones:  python3 tools/lib/tones.py --loop <out dir> <id,id,...>
Per tone at least 3 s long: tries 8 starts between 1.0 and 2.0 s, for each the end 0.8 to 1.6 s later whose next
1024 samples match the start's best; keeps the best pair. Writes `loop: [start, end]` (samples at 44.1 kHz) and
`seam` (difference of the two windows over their level; under 0.15 is clean, over 0.3 is heard) in index.json."""
import sys, re, json, os, subprocess, hashlib, urllib.request, urllib.parse, tempfile
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

def find_loop(x, rate, w=1024):
    best = None
    for s in np.linspace(1.0, 2.0, 8):
        s = int(s * rate); a = x[s:s + w]
        lo, hi = s + int(0.8 * rate), min(s + int(1.6 * rate), len(x) - int(0.3 * rate) - w)
        if hi - lo < rate * 0.2: continue
        seg = x[lo:hi + w]; c = np.cumsum(np.r_[0, seg ** 2])
        err = (c[w:] - c[:-w]) - 2 * np.correlate(seg, a, 'valid') + (a ** 2).sum()
        k = int(err.argmin()); seam = float(np.sqrt(max(err[k], 0) / max((a ** 2).sum(), 1e-12)))
        if best is None or seam < best[2]: best = (s, lo + k, seam)
    return best

if '--loop' in sys.argv:
    out, ids = sys.argv[2], sys.argv[3].split(',')
    rows = json.load(open(f'{out}/index.json'))
    for r in rows:
        if r['inst'] not in ids or r['sec'] < 3: continue
        x, rate = sf.read(f"{out}/{r['file']}"); b = find_loop(x, rate)
        if not b: continue
        r['loop'], r['seam'] = [b[0], b[1]], round(b[2], 3)
        print(f"{r['id']:24} loop {b[0]/rate:.3f}-{b[1]/rate:.3f} s  seam {b[2]:.3f}")
    open(f'{out}/index.json', 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
    sys.exit()

args = [a for a in sys.argv[1:] if not a.startswith('--')]
opt = lambda k, d: (sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d)
tree, repo, commit, iid, out, rx = args[:6]
MAX, STEP, KIND = float(opt('--max', 6)), int(opt('--step', 3)), opt('--kind', 'pitched')
OCT = 12 * int(opt('--octave', 0))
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

found, hits = {}, {}
for t in json.load(open(tree))['tree']:
    m = re.search(rx, t['path'])
    if t['type'] == 'blob' and m and KIND == 'oneshot': hits[m.group('hit')] = t['path']
    elif t['type'] == 'blob' and m: found.setdefault(midi(m.group('note')) + OCT, t['path'])
if KIND == 'oneshot':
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
tmp = tempfile.mkdtemp()
for n in pick:
    src = found[n]
    url = f'https://raw.githubusercontent.com/{repo}/{commit}/' + urllib.parse.quote(src)
    raw = f'{tmp}/in.wav'; urllib.request.urlretrieve(url, raw)
    x, rate = sf.read(raw, always_2d=True); x = x.mean(axis=1)
    if rate != 44100: x = resample_poly(x, 44100, rate); rate = 44100
    env = np.abs(x); start = int(np.argmax(env > env.max() * 0.02)); x = x[max(0, start - 64):]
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
    hz = pitch(x, rate, want) if KIND == 'pitched' else None
    cents = round(1200 * np.log2(hz / want)) if hz else None
    seg = x[int(rate * 0.05):int(rate * 1.0)]; sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / rate)
    k = int(np.argmax((sp > sp.max() * 10 ** (-25 / 20)) & (fr > want * 0.4))); k += int(np.argmax(sp[k:k + int(want * 0.2 / fr[1]) + 2]))
    low = round(float(fr[k] / want), 2)
    b = open(f'{out}/{file}', 'rb').read()
    rows.append({'id': f'{iid}/{name(n)}', 'inst': iid, 'note': name(n), 'midi': n, 'file': file, 'sec': round(len(x) / rate, 2),
                 'cents': cents, 'low': low, 'faded': cut, 'bytes': len(b), 'sha': hashlib.sha1(b).hexdigest()[:10],
                 'src': f'{repo}@{commit[:7]}:{src}', 'licence': 'CC0-1.0'})
    print(f"{name(n):5} {len(x)/rate:5.2f} s  {'faded' if cut else 'whole'}  pitch {cents if cents is not None else '?':>4} cents  low {low:4.2f}  {len(b)//1024} KB")
rows.sort(key=lambda r: (r['inst'], r['midi']))
open(idx_path, 'w').write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
mine = [r for r in rows if r['inst'] == iid]
print(f"{iid}: {len(mine)} tones, {sum(r['bytes'] for r in mine)//1024} KB, {notes[0]}-{notes[-1]} midi, {len(notes)} recorded")
