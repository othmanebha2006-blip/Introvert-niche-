import sherpa_onnx, soundfile as sf, sys, json, numpy as np
M=sys.argv[1]+'/sherpa-onnx-zipformer-en-2023-06-26'
rec=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=f'{M}/encoder-epoch-99-avg-1.int8.onnx',decoder=f'{M}/decoder-epoch-99-avg-1.int8.onnx',joiner=f'{M}/joiner-epoch-99-avg-1.int8.onnx',tokens=f'{M}/tokens.txt',num_threads=8,decoding_method='modified_beam_search')
a,sr=sf.read(sys.argv[2],dtype='float32')
words=[]; CH=12.0; OV=2.0; st=0.0
while st < len(a)/sr:
    seg=a[int(st*sr):int((st+CH)*sr)]
    s=rec.create_stream(); s.accept_waveform(sr,seg); rec.decode_stream(s); r=s.result
    cur=None
    for tok,t in zip(r.tokens,r.timestamps):
        t+=st
        if tok.startswith(' ') or cur is None:
            if cur: words.append(cur)
            cur=[tok.strip(),t]
        else: cur[0]+=tok
    if cur: words.append(cur)
    st+=CH-OV
# dedupe overlaps: keep words in time order, drop ones within overlap duplicates
words.sort(key=lambda w:w[1]); out=[]
for w,t in words:
    if out and w==out[-1][0] and t-out[-1][1]<0.5: continue
    if out and t<out[-1][1]+0.02: continue
    out.append([w,round(t,2)])
json.dump(out,open(sys.argv[3],'w'))
line=''
for w,t in out:
    line+=f'{w}@{t:.2f} '
print(line)
