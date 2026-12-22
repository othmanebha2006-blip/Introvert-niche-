import sherpa_onnx,soundfile as sf,sys,json
D='m/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8/'
r=sherpa_onnx.OfflineRecognizer.from_transducer(encoder=D+'encoder.int8.onnx',decoder=D+'decoder.int8.onnx',joiner=D+'joiner.int8.onnx',tokens=D+'tokens.txt',num_threads=4,model_type='nemo_transducer')
a,sr=sf.read(sys.argv[1],dtype='float32');s=r.create_stream();s.accept_waveform(sr,a);r.decode_stream(s);R=s.result
W=[]
for t,k in zip(R.timestamps,R.tokens):
    if k.startswith((' ','▁')) or not W: W.append([round(t,2),k.strip(' ▁')])
    else: W[-1][1]+=k
json.dump(W,open(sys.argv[2],'w'));print(len(a)/sr);print(' '.join(f'{t}|{w}' for t,w in W))
