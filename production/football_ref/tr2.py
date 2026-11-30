import sherpa_onnx, soundfile as sf, sys, json
M=sys.argv[1]; wav=sys.argv[2]
rec=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=f'{M}/sherpa-onnx-whisper-small.en/small.en-encoder.int8.onnx',decoder=f'{M}/sherpa-onnx-whisper-small.en/small.en-decoder.int8.onnx',tokens=f'{M}/sherpa-onnx-whisper-small.en/small.en-tokens.txt',language='en',task='transcribe',num_threads=8)
cfg=sherpa_onnx.VadModelConfig(); v=cfg.silero_vad; v.model=f'{M}/silero_vad.onnx'; v.min_silence_duration=0.08; v.min_speech_duration=0.1; v.threshold=0.5; v.max_speech_duration=6.0; cfg.sample_rate=16000
vad=sherpa_onnx.VoiceActivityDetector(cfg,buffer_size_in_seconds=120)
a,sr=sf.read(wav,dtype='float32'); out=[]
def drain():
    while not vad.empty():
        seg=vad.front; s=rec.create_stream(); s.accept_waveform(sr,seg.samples); rec.decode_stream(s)
        st=seg.start/sr; en=st+len(seg.samples)/sr; t=s.result.text.strip()
        out.append(dict(start=round(st,2),end=round(en,2),text=t)); print(f'{st:6.2f}-{en:6.2f} {t}'); vad.pop()
for i in range(0,len(a),512):
    vad.accept_waveform(a[i:i+512]); drain()
vad.flush(); drain()
json.dump(out,open(sys.argv[3],'w'),indent=1)
