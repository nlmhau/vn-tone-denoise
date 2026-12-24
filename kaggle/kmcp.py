# minimal client for Kaggle's official MCP server (https://www.kaggle.com/mcp); one request at a time, no parallel calls.
# The API token is never in this file: in the cloud session the network proxy adds it; elsewhere set KAGGLE_API_TOKEN.
import json,os,time,requests
URL='https://www.kaggle.com/mcp'; T=os.environ.get('KAGGLE_API_TOKEN',''); H={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
if T and not T.startswith('KGAT_000'): H['Authorization']='Bearer '+T
_n=[0]   # no session: a cookie kept from an earlier answer makes the server ignore the token
def rpc(method,params,timeout=50):
    _n[0]+=1; r=requests.post(URL,headers=H,json=dict(jsonrpc='2.0',id=_n[0],method=method,params=params),timeout=timeout)
    if r.status_code!=200: return dict(http=r.status_code,retry=r.headers.get('Retry-After'),text=r.text[:300])
    r.encoding='utf-8'; b=[l[5:].strip() for l in r.text.splitlines() if l.startswith('data:')] or [r.text]
    return json.loads(b[-1])
def tool(name,**req):
    d=rpc('tools/call',dict(name=name,arguments=dict(request=req)))
    if 'result' not in d: return False,d
    c=d['result']; t='\n'.join(x.get('text','') for x in c.get('content',[]) if x.get('type')=='text')
    return not c.get('isError'),(c.get('structuredContent') or t or c)
