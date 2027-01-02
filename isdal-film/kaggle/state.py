# what Kaggle says about every version of the render notebook, its settings and its raw answers (no keys are printed)
import os,json
from kaggle.api.kaggle_api_extended import KaggleApi
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelRequest,ApiGetKernelSessionStatusRequest,ApiListKernelSessionOutputRequest
a=KaggleApi(); a.authenticate(); U=os.environ['KAGGLE_USERNAME']; S='isdal-film-render'
with a.build_kaggle_client() as k:
    c=k.kernels.kernels_api_client; r=ApiGetKernelRequest(); r.user_name=U; r.kernel_slug=S; m=c.get_kernel(r).metadata
    for f in('id','title','last_run_time','kernel_type','enable_gpu','enable_internet','is_private','current_version_number','machine_shape','docker_image'): print(f,'=',getattr(m,f,None))
    for v in range(m.current_version_number or 1,0,-1):
        q=ApiGetKernelSessionStatusRequest(); q.user_name=U; q.kernel_slug=S
        try:
            q.version_label=a._kernel_version_label(str(v)); s=c.get_kernel_session_status(q); print('version',v,s.status,s.failure_message)
        except Exception as e: print('version',v,type(e).__name__,str(e)[:160])
    h=c._client
    try:
        q=ApiGetKernelSessionStatusRequest(); q.user_name=U; q.kernel_slug=S; rq=h._prepare_request('kernels.KernelsApiService','GetKernelSessionStatus',q); x=h._session.send(rq); print('raw status',x.status_code,x.text[:600])
    except Exception as e: print('raw',type(e).__name__,str(e)[:200])
