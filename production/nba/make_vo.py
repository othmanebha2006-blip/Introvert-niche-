import sherpa_onnx, soundfile as sf, numpy as np, json, sys
S=sys.argv[1]; M=S+'/models/kokoro-multi-lang-v1_0'; SID=int(sys.argv[2]); SP=float(sys.argv[3])
cfg=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=f'{M}/model.onnx',voices=f'{M}/voices.bin',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',dict_dir=f'{M}/dict',lexicon=f'{S}/nba/lex-extra.txt,{M}/lexicon-us-en.txt,{M}/lexicon-zh.txt'),num_threads=8))
tts=sherpa_onnx.OfflineTts(cfg); sr=tts.sample_rate
P=json.load(open(S+'/nba/phrases.json'))
out=[]; segs=[]; t=0.15; pad=np.zeros(int(sr*0.15))
segs.append(pad)
for p in P:
    a=np.array(tts.generate(p['say'],sid=SID,speed=SP).samples,dtype=np.float32)
    env=np.abs(a)>0.01; i0=max(0,np.argmax(env)-int(0.01*sr)); i1=len(a)-np.argmax(env[::-1])+int(0.03*sr); a=a[i0:i1]
    out.append(dict(id=p['id'],start=round(t,3),end=round(t+len(a)/sr,3),say=p['say']))
    gap=np.zeros(int(sr*p.get('gap',0.06))); segs+= [a,gap]; t+=len(a)/sr+len(gap)/sr
x=np.concatenate(segs); x=x/np.abs(x).max()*0.89
sf.write(S+'/nba/vo.wav',x,sr); json.dump(out,open(S+'/nba/vo_times.json','w'),indent=1)
for o in out: print(f"{o['start']:6.2f}-{o['end']:6.2f} {o['say']}")
print('total',round(len(x)/sr,2))
