# status of notebooks of the second team account through the official API (one question per 90 s in turn; 429 answers are waited out). Prints only changes; stops when one of them ends.
# usage: kwait2.py W 'name|HH:MM' ...   (HH:MM UTC: first time to ask)      VT_ONCE=1: one question per notebook, then stop
import sys,os,time,requests; from kapi import P
from kagglesdk import KaggleClient
from kagglesdk.kernels.types.kernels_api_service import ApiGetKernelSessionStatusRequest
W=sys.argv[1]; u=open(W+'/kg/.user2').read().strip(); Q=[dict(zip(('n','t'),(a+'|00:00').split('|'))) for a in sys.argv[2:]]; say=lambda *a:print(time.strftime('%T',time.gmtime()),*[str(x).replace(u,'<user2>') for x in a],flush=True); last={}; k=0; once=os.environ.get('VT_ONCE')=='1'
def status(n):
    try:
        with KaggleClient(api_token=P) as c:
            r=ApiGetKernelSessionStatusRequest(); r.user_name=u; r.kernel_slug='vn-tone-'+n; a=c.kernels.kernels_api_client.get_kernel_session_status(r)
        return str(a.status).split('.')[-1],(a.failure_message or '')[:200]
    except requests.exceptions.HTTPError as e: return f'HTTP {e.response.status_code}',''
    except Exception as e: return type(e).__name__,str(e)[:100]
while True:
    due=[q for q in Q if time.strftime('%H:%M',time.gmtime())>=q['t'] or once]
    if not due: time.sleep(10); continue
    q=due[k%len(due)]; k+=1; s,m=status(q['n'])
    if s!=last.get(q['n']): say(q['n'],s,m); last[q['n']]=s
    if s.startswith(('COMPLETE','ERROR','CANCEL')) and not once: say(q['n'],'ended'); break
    if once and k>=len(Q): break
    time.sleep(5 if once else 90)
