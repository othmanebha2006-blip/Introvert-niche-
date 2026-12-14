import re, json
from pocketsphinx import Decoder
raw=open('voice16.raw','rb').read()
t=open('script.txt').read()
disp=t.split()  # display tokens keep punctuation
norm=[]
for tok in disp:
    w=tok.replace('a.m.','a m').replace('-',' ')
    norm.append(re.findall(r"[A-Za-z']+",w))
flat=[w.lower() for ws in norm for w in ws]
d=Decoder(samprate=16000,bestpath=False)
d.add_word('hoodie','HH UH D IY',True)
d.set_align_text(' '.join(flat))
d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
d.set_alignment()
d.start_utt(); d.process_raw(raw,full_utt=True); d.end_utt()
al=[(w.name,w.start/100,(w.start+w.duration)/100) for w in d.get_alignment() if w.name not in ('<s>','</s>','<sil>','(NULL)')]
print(len(al),len(flat))
al=[a for a in al]
# map to display tokens
out=[];i=0
for tok,ws in zip(disp,norm):
    seg=al[i:i+len(ws)]; i+=len(ws)
    out.append({'w':tok,'s':round(seg[0][1],2),'e':round(seg[-1][2],2)})
json.dump(out,open('words.json','w'),indent=0)
for o in out[:12]+out[-8:]: print(o)
