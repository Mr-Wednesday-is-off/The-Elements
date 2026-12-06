"""Adds uses, facts, valence info and orbital counts to src/elements.json, and waveform peaks to src/cues.json."""
import json, re, sys, warnings
from pathlib import Path
warnings.filterwarnings('ignore')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from content import C
from mendeleev import element
els = json.loads((ROOT / 'src/elements.json').read_text())
for e in els:
    z = e['z']; u, f = C[z]; e['u'] = u; e['f'] = f
    occ = {}
    for orb in str(element(z).ec).split():
        m = re.match(r'(\d+)([spdfg])(\d+)', orb)
        if m: occ[(int(m.group(1)), m.group(2))] = int(m.group(3))
    n = e['p']; b = e['b']
    s = occ.get((n, 's'), 0); p = occ.get((n, 'p'), 0); d = occ.get((n-1, 'd'), 0); ff = occ.get((n-2, 'f'), 0)
    if b in ('s', 'p'): ve = s + p; vb = f'{n}{b}'
    elif b == 'd': ve = s + d; vb = f'{n-1}d'
    else: ve = s + d + ff; vb = f'{n-2}f'
    if z == 2: vb = '1s'
    e['vb'] = vb; e['ve'] = ve; e['oc'] = [s, p, d, ff]
(ROOT / 'src/elements.json').write_text(json.dumps(els, ensure_ascii=False, separators=(',', ':')))
import numpy as np, librosa
y, sr = librosa.load(str(ROOT / 'src/the-elements.mp3'), sr=22050, mono=True)
N = 480; seg = len(y) // N
peaks = np.array([np.sqrt(np.mean(y[i*seg:(i+1)*seg]**2)) for i in range(N)])
peaks = (peaks / peaks.max()) ** 0.8
cues = json.loads((ROOT / 'src/cues.json').read_text())
cues['wave'] = [round(float(v), 3) for v in peaks]
(ROOT / 'src/cues.json').write_text(json.dumps(cues, separators=(',', ':')))
for z in (1, 18, 26, 32, 81, 88, 92):
    e = els[z-1]; print(z, e['s'], e['vb'], e['ve'], e['oc'], e['u'][0])
print('wave', len(cues['wave']))
