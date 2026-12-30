import json,os,sys,subprocess,torch
torch.set_num_threads(2)
from chatterbox.tts import ChatterboxTTS
m=ChatterboxTTS.from_pretrained('cpu')
for seed in map(int,sys.argv[1].split(',')):
    for l in json.load(open('vo2/script.json')):
        p=f"vo2/takes/{l['id']}_{seed}.wav"
        if l.get('who') or os.path.exists(p) or (len(sys.argv)>2 and l['id'] not in sys.argv[2].split(',')): continue
        torch.manual_seed(seed);w=m.generate(l['text'],exaggeration=.65,cfg_weight=.35,temperature=.75).squeeze().cpu().numpy()
        subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(m.sr),'-ac','1','-i','-',p],input=w.astype('float32').tobytes(),check=True);print(p,flush=True)
