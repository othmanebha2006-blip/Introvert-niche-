import sherpa_onnx as s,soundfile as sf,numpy as np,time
c=s.OfflineSourceSeparationConfig(model=s.OfflineSourceSeparationModelConfig(uvr=s.OfflineSourceSeparationUvrModelConfig(model='m/UVR-MDX-NET-Voc_FT.onnx'),num_threads=4,debug=False))
m=s.OfflineSourceSeparation(c)
for i,end in((3,85),):
    t=time.time();a,sr=sf.read(f'ref/w{i}.wav',dtype='float32',always_2d=True);a=a[:end*sr];H=12*sr;P=sr;out=[np.zeros_like(a),np.zeros_like(a)]
    for k in range(0,len(a),H):
        lo=max(0,k-P);hi=min(len(a),k+H+P);o=m.process(sample_rate=sr,samples=np.ascontiguousarray(a[lo:hi].T))
        for q in(0,1):
            d=np.array(o.stems[q].data).T;e=min(len(a),k+H);seg=d[k-lo:e-lo];out[q][k:k+len(seg)]=seg
    for q in(0,1): sf.write(f'ref/stem{i}_{q}.wav',out[q],sr)
    print(i,round(time.time()-t),[float(np.sqrt((x**2).mean())) for x in out],flush=True)
