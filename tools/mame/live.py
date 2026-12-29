"""Drive a live MAME session. usage: live.py ID "cmd; cmd; ..." [--out PNG]
cmds: step N [Btn ...] (2-prefix = pad 2) | tap Btn [N] | shot | bot N | poke A V | hold A V | unhold | dump NAME | reload | quit"""
import sys, os, time, glob, uuid
from pathlib import Path
R = Path(__file__).resolve().parents[2]; M = R / 'work/emulator/mame'
def send(i, text, timeout=100):
    D = M / f'live_{i}'; seq = uuid.uuid4().hex[:8]; L = ['seq ' + seq]
    for c in filter(None, (x.strip() for x in text.split(';'))):
        w = c.split()
        L += [f'step 5 {w[1]}', f'step {w[2] if len(w) > 2 else 15}'] if w[0] == 'tap' else [c]
    t = D / 'cmd.tmp'; t.write_text('\n'.join(L + ['END'])); 
    while (D / 'cmd.txt').exists(): time.sleep(.02)
    os.replace(t, D / 'cmd.txt'); e = time.time() + timeout
    while time.time() < e:
        for f in ('ack.txt', 'ack.tmp'):      # the rename can lose a race with this reader
            try:
                a = (D / f).read_text()
                if a.startswith(seq) and len(a) > 10: return a[9:]
            except OSError: pass
        time.sleep(.1)
    raise SystemExit('timeout waiting for MAME')
def shots(i): return sorted(glob.glob(str(M / f'snap_{i}/saturnjp/*.png')))
if __name__ == '__main__':
    i, text = sys.argv[1:3]; b = len(shots(i)); print('frame', send(i, text)); new = shots(i)[b:]; print(len(new), 'shots')
    if '--out' in sys.argv and new:
        from PIL import Image
        I = [Image.open(f).convert('RGB') for f in new]; c = min(4, len(I)); S = Image.new('RGB', (322 * c, 226 * -(-len(I) // c)), (80, 0, 80))
        for k, im in enumerate(I): S.paste(im, (k % c * 322, k // c * 226))
        S.save(sys.argv[sys.argv.index('--out') + 1])
