import sys, torch
from df.enhance import enhance, init_df, load_audio, save_audio
import os; model, st, _ = init_df(os.path.expanduser("~/.cache/DeepFilterNet/DeepFilterNet3"))
audio, _ = load_audio(sys.argv[1], sr=st.sr())
out = enhance(model, st, audio, atten_lim_db=18)   # cap reduction at 18 dB: keeps voice natural
save_audio(sys.argv[2], out, st.sr())
