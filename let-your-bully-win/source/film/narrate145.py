"""Narrator voice 6 at Miko's pace. See references/voice.md."""
import argparse, json, os, subprocess, sys
import numpy as np
SR = 24000; TARGET = 145; SLOWEST = .88; SEEDS = (7, 11, 23)

def load(path, tempo=1.0):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR)]
    if tempo != 1: cmd += ['-af', f'atempo={tempo:.4f}']
    a = np.frombuffer(subprocess.run(cmd + ['-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'float32')
    loud = np.where(abs(a) > .012)[0]
    if not len(loud): sys.exit(f'{path} is silent')
    a = a[max(0, loud[0] - 400):loud[-1] + 1500].copy()
    n = min(240, len(a) // 2); a[:n] *= np.linspace(0, 1, n); a[-n:] *= np.linspace(1, 0, n)
    return a * (.1 / max(1e-6, np.sqrt((a ** 2).mean())))

def save(path, a):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', path],
                   input=np.clip(a, -1, 1).astype('float32').tobytes(), check=True)

def words(l): return len(l['text'].split())

def check(L):
    total = sum(map(words, L)); cast = sum(words(l) for l in L if l.get('who')); warn = []
    if cast > .10 * total: warn.append(f'characters speak {cast / total:.0%} of the words; keep it rare (under 10%)')
    if not any(l.get('pause', .5) >= 1.5 for l in L): warn.append('no long pause (about 2 s) before a surprise')
    for a, b in zip(L, L[1:]):
        if a.get('who') and b.get('who'): warn.append(f"{a['id']} and {b['id']}: two character lines in a row")
    for l in L:
        if words(l) > 18: warn.append(f"{l['id']}: {words(l)} words, split it")
        if any(c.isdigit() for c in l['text']): warn.append(f"{l['id']}: write numbers as words")
    print(f'{len(L)} lines, {total} words, about {total / TARGET * 60:.0f} s'); [print('WARN', w) for w in warn]

def generate(L, takes):
    todo = [(l, s) for l in L if not l.get('who') for s in SEEDS if not os.path.exists(f"{takes}/{l['id']}_{s}.wav")]
    if not todo: return
    import torch
    from chatterbox.tts import ChatterboxTTS
    m = ChatterboxTTS.from_pretrained('cuda' if torch.cuda.is_available() else 'cpu')
    for l, s in todo:
        torch.manual_seed(s)
        w = m.generate(l['text'], exaggeration=.65, cfg_weight=.35, temperature=.75).squeeze().cpu().numpy()
        raw = f"{takes}/{l['id']}_{s}.wav"
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(m.sr), '-ac', '1', '-i', '-', raw], input=w.astype('float32').tobytes(), check=True)
        print('made', raw, flush=True)

def join(L, takes, out):
    files = []
    for l in L:
        c = [f"{takes}/{l['id']}{e}" for e in ('.wav', '.mp3')] if l.get('who') else [f"{takes}/{l['id']}_{l.get('seed', SEEDS[0])}.wav"]
        f = next((x for x in c if os.path.exists(x)), None)
        if not f: sys.exit(f"missing {c[0]}" + (' (character line: make it in ElevenLabs)' if l.get('who') else ''))
        files.append(f)
    pauses = [max(l.get('pause', .5), .3 if n and n.get('who') else 0) for l, n in zip(L, L[1:] + [None])]
    n = sum(map(words, L)); clips = [load(f) for f in files]
    said = sum(len(c) for c, l in zip(clips, L) if not l.get('who')) / SR
    fixed = sum(len(c) for c, l in zip(clips, L) if l.get('who')) / SR + sum(pauses)
    room = n / TARGET * 60 - fixed
    tempo = min(1, max(SLOWEST, said / room)) if room > 0 else 1
    if tempo < .995: clips = [c if l.get('who') else load(f, tempo) for c, l, f in zip(clips, L, files)]
    t = 0; parts = []; times = []
    for l, c, p in zip(L, clips, pauses):
        times.append(dict(id=l['id'], who=l.get('who', 'narrator'), text=l['text'], start=round(t, 3), end=round(t + len(c) / SR, 3)))
        parts += [c, np.zeros(int(p * SR), 'float32')]; t += len(c) / SR + int(p * SR) / SR
    save(f'{out}/narration.wav', np.concatenate(parts)); json.dump(times, open(f'{out}/timing.json', 'w'), indent=1, ensure_ascii=False)
    wpm = n / t * 60; print(f'{t:.1f} s, {wpm:.0f} words a minute, narrator speed x{tempo:.2f}')
    if abs(wpm - TARGET) > 15: print('WARN pace is off 150:', 'lengthen pauses (0.7 at most, except the surprise)' if wpm > TARGET else 'shorten pauses')

p = argparse.ArgumentParser(); p.add_argument('script'); p.add_argument('out')
p.add_argument('--check', action='store_true'); p.add_argument('--join', action='store_true'); a = p.parse_args()
L = json.load(open(a.script)); check(L)
if not a.check:
    takes = f'{a.out}/takes'; os.makedirs(takes, exist_ok=True)
    if not a.join: generate(L, takes)
    join(L, takes, a.out)
