# Poly Haven (CC0) downloader for The Raid; resolution from PHRES (default 2k)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'the-call'))
import ph_fetch as F
res=os.environ.get('PHRES','2k')
for a in sys.argv[1:]:
    try: print(a, F.fetch(a, res), flush=True)
    except Exception as e: print(a, 'FAIL', e, flush=True)
