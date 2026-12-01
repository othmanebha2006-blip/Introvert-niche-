import sherpa_onnx, soundfile as sf, numpy as np, sys, time
m, inp, out = sys.argv[1], sys.argv[2], sys.argv[3]
cfg = sherpa_onnx.OfflineSourceSeparationConfig(model=sherpa_onnx.OfflineSourceSeparationModelConfig(
    uvr=sherpa_onnx.OfflineSourceSeparationUvrModelConfig(model=m), num_threads=4))
sp = sherpa_onnx.OfflineSourceSeparation(cfg)
a, sr = sf.read(inp, dtype='float32', always_2d=True)
t0 = time.time(); o = sp.process(sample_rate=sr, samples=np.ascontiguousarray(a.T))
print('stems', len(o.stems), 'sr', o.sample_rate, 'secs', round(time.time() - t0, 1))
for k, st in enumerate(o.stems):
    d = np.array(st.data); rms = 20 * np.log10(np.sqrt((d ** 2).mean()) + 1e-9)
    sf.write(f'{out}_stem{k}.wav', d.T, o.sample_rate); print('stem', k, d.shape, 'rms dB %.1f' % rms)
