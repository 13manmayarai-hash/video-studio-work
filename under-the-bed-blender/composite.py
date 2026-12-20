"""Put the kit's people layer into the Blender room: final = room where the mask is black, the people where it is white.
The mask is the Blender render of the people sheet with the whole room in black, so anything in front of them covers them."""
import sys, os
from PIL import Image, ImageChops
d = sys.argv[1]
for f in sorted(os.listdir(d)):
    if not (f.startswith("room_") and f.endswith(".png")): continue
    n = f[5:-4]; room = Image.open(os.path.join(d, f)).convert("RGB")
    pp, mp = os.path.join(d, f"people_{n}.png"), os.path.join(d, f"mask_{n}.png")
    if not (os.path.exists(pp) and os.path.exists(mp)): room.save(os.path.join(d, f"final_{n}.png")); print("room only", n); continue
    people = Image.open(pp).convert("RGBA").resize(room.size); mask = Image.open(mp).convert("L").resize(room.size)
    out = Image.composite(people.convert("RGB"), room, mask)
    out.save(os.path.join(d, f"final_{n}.png")); print("final", n)
