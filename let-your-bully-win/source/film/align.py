import json,glob,re,sys,os
from faster_whisper import WhisperModel
m=WhisperModel('base.en',compute_type='int8',cpu_threads=2);L=json.load(open('vo2/script.json'));A=json.load(open('vo2/words.json')) if os.path.exists('vo2/words.json') else {}
N=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower().replace('-',' ')).split()
import difflib
for l in L:
    for p in sorted(glob.glob(f"vo2/takes/{l['id']}_*.wav")+glob.glob(f"vo2/takes/{l['id']}.mp3")):
        if p in A: continue
        s,_=m.transcribe(p,word_timestamps=True,initial_prompt='Krag, Brock.');w=[(x.word.strip(),round(x.start,2),round(x.end,2)) for q in s for x in q.words];r=difflib.SequenceMatcher(None,N(l['text']),N(' '.join(x[0] for x in w))).ratio();A[p]=dict(r=round(r,2),w=w)
        if r<.99: print(p,round(r,2),'|',l['text'],'|',' '.join(x[0] for x in w),flush=True)
json.dump(A,open('vo2/words.json','w'))
