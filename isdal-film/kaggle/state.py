# what Kaggle says about every version of the film's render notebooks; with "wait" it ends as soon as one of them leaves the queue
import os,sys,time
from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest,ApiGetKernelSessionStatusRequest
U=os.environ['KAGGLE_USERNAME']; NB=('isdal-film-render','isdal-film-render-b')
def look(full=False):
    a=KaggleApi(); a.authenticate(); out={}
    with a.build_kaggle_client() as k:
        c=k.kernels.kernels_api_client
        for S in NB:
            r=ApiGetKernelRequest(); r.user_name=U; r.kernel_slug=S
            try: m=c.get_kernel(r).metadata
            except Exception as e: print('version',S,'none yet',type(e).__name__,str(e)[:120]); continue
            if full: print('settings',S,dict(gpu=m.enable_gpu,internet=m.enable_internet,card=m.machine_shape,versions=m.current_version_number))
            n=m.current_version_number or 1
            for v in range(n,max(0,n-3),-1):
                q=ApiGetKernelSessionStatusRequest(); q.user_name=U; q.kernel_slug=S; q.version_label=f'v{v}'
                try: s=c.get_kernel_session_status(q); out[(S,v)]=s.status.name; print('version',S,v,s.status.name,s.failure_message or '',flush=True)
                except Exception as e: print('version',S,v,type(e).__name__,str(e)[:120])
    return out
if 'wait' not in sys.argv: look(True); sys.exit()
T0=time.time(); first=None
while time.time()-T0<340*60:
    print(time.strftime('%H:%M'),flush=True)
    try: o=look()
    except Exception as e: print('no answer',type(e).__name__); time.sleep(120); continue
    first=first or o
    if any(v!='QUEUED' and first.get(k)=='QUEUED' for k,v in o.items()) or any(v=='RUNNING' for v in o.values()): print('CHANGED',o); sys.exit()
    time.sleep(150)
