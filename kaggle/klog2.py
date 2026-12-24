# log of a notebook of the second team account through the official API: complete if it has ended, else the live stream for a few seconds. usage: klog2.py W name <file for the text> [seconds]
import sys,json,time,requests; from kapi import P
from kagglesdk import KaggleClient
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelSessionLogsStreamRequest
def log(W,n,sec=20):
    u=open(W+'/kg/.user2').read().strip(); r=ApiGetKernelSessionLogsStreamRequest(); r.user_name=u; r.kernel_slug='vn-tone-'+n
    with KaggleClient(api_token=P) as c:
        x=c.kernels.kernels_api_client.get_kernel_session_logs_stream(r); ct=x.headers.get('content-type','')
        if 'json' in ct: L=json.loads(x.content.decode('utf-8','replace')); return 'ended',''.join(e.get('data','') for e in L)
        t=time.time(); o=[]
        try:
            for l in x.iter_lines(decode_unicode=True):
                if l and l.startswith('data:'):
                    q=l[5:].strip()
                    if 'END_OF_LOG' in q: return 'ended',''.join(o)
                    try: q=json.loads(q); o.append(q.get('data','') if isinstance(q,dict) else str(q)+'\n')
                    except Exception: o.append(q+'\n')
                if time.time()-t>sec: break
        except requests.exceptions.RequestException: pass
        return 'running',''.join(o)
if __name__=='__main__':
    W,n,f=sys.argv[1:4]; s,t=log(W,n,float(sys.argv[4]) if len(sys.argv)>4 else 20); open(f,'w',encoding='utf-8').write(t); print(n,s,len(t),'characters')
