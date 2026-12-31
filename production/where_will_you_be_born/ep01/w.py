import whisper,json,sys
m=whisper.load_model("small.en");r=m.transcribe(sys.argv[1],word_timestamps=True,fp16=False)
w=[[round(float(x["start"]),2),round(float(x["end"]),2),x["word"].strip()] for g in r["segments"] for x in g["words"]]
json.dump(w,open(sys.argv[2],"w"));print(" ".join(f"{x[2]}@{x[0]}-{x[1]}" for x in w))
