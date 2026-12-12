import time, torch, torchaudio as ta, sys
from chatterbox.tts import ChatterboxTTS
t=time.time(); m=ChatterboxTTS.from_pretrained(device="cpu"); print("load",round(time.time()-t))
lines=["It's a warm summer night in the English countryside, and the railway line through the fields is dark and empty.",
"Beside the tracks stands a signal. Green means go, and right now, it's green.",
"A man in a boiler suit climbs up the post and pulls a leather glove over the green lamp. Then he wires a battery to the red one."]
outs=[]
for i,l in enumerate(lines):
    t=time.time(); w=m.generate(l, audio_prompt_path="ref/ref18.wav", exaggeration=0.45, cfg_weight=0.5)
    print(i, round(time.time()-t),"s for",round(w.shape[1]/m.sr,1),"s audio"); outs+= [w, torch.zeros(1,int(m.sr*0.6))]
ta.save("cold_open_test.wav", torch.cat(outs,1), m.sr)
