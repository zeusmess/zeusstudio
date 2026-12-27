"""Re-cut the arab-1 voice lines from the raw ElevenLabs takes at the quietest point between sentences
(so no line carries a tail of the previous word or loses its own last syllable), with short fades."""
import json, subprocess, numpy as np, os
SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
def dec(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def quietest(a, t0, t1):
    i0, i1 = int(max(0, t0) * SR), int(min(len(a) / SR, t1) * SR); hop = int(.005 * SR); w = int(.02 * SR)
    best, bt = 1e9, (t0 + t1) / 2
    for i in range(i0, max(i0 + 1, i1 - w), hop):
        e = float(np.sqrt(np.mean(a[i:i + w] ** 2)))
        if e < best: best, bt = e, (i + w / 2) / SR
    return bt
B = json.load(open(os.path.join(HERE, 'bounds.json'))); S = json.load(open(os.path.join(HERE, 'script.json')))
n = 102; report = []
for ci, chunk in enumerate(S):
    a = dec(os.path.join(HERE, 'raw', f'c{ci}.mp3')); bb = B[f'c{ci}']; cuts = []
    for j in range(len(bb) - 1):
        cuts.append(quietest(a, bb[j][1] - .06, bb[j + 1][0] + .06))
    starts = [max(0, bb[0][0] - .05)] + cuts; ends = cuts + [min(len(a) / SR, bb[-1][1] + .3)]
    for j, (s0, e0) in enumerate(zip(starts, ends)):
        seg = a[int(s0 * SR):int(e0 * SR)].copy(); f = int(.012 * SR)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        p = os.path.join(HERE, '..', 'lines', f'{n:02d}.mp3')
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-q:a', '2', p], input=seg.tobytes(), check=True)
        report.append(f'{n}: c{ci} {s0:6.2f}-{e0:6.2f}'); n += 1
print('\n'.join(report))
# replaced takes (one file per line), applied after the chunk cuts
for n, f in {133: 'fix133.mp3', 109: 'fix109.mp3', 116: 'fix116.mp3', 138: 'fix138.mp3'}.items():
    a = dec(os.path.join(HERE, 'raw', f)); hop = int(.01 * SR); k = len(a) // hop
    loud = np.where(20 * np.log10(np.sqrt(np.mean(a[:k * hop].reshape(k, hop) ** 2, 1)) + 1e-9) > -45)[0]
    seg = a[max(0, loud[0] * hop - int(.04 * SR)):min(len(a), (loud[-1] + 1) * hop + int(.15 * SR))].copy(); fd = int(.012 * SR)
    seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-q:a', '2', os.path.join(HERE, '..', 'lines', f'{n}.mp3')], input=seg.tobytes(), check=True)
    print('replaced', n)
