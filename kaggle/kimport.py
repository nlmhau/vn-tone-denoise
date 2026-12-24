# makes the script of a CPU notebook for the second team account that copies the bundle (inputs of the training script) from the first account:
# the temporary download links of the private notebook output "vn-tone-bundle" are asked for once through Kaggle's MCP server and written into the private script; every file is checked against size and hash.
# usage: kimport.py W   -> W/kg/bundle2/bundle2.py (contains temporary links: never goes into the repository)
import sys,os,json; from kmcp import tool
W=sys.argv[1]; u=open(W+'/kg/.user').read().strip(); REF={x['file']:x for x in json.load(open(W+'/kg/acc2/bundle_files.json'))}
U={}; tok=None
for page in range(5):
    q=dict(userName=u,kernelSlug='vn-tone-bundle',pageSize=100,hasPageSize=True)
    if tok: q.update(pageToken=tok,hasPageToken=True)
    ok,x=tool('list_notebook_session_output',**q)
    if not ok: raise SystemExit('list refused: '+str(x)[:200].replace(u,'<user>'))
    d=json.loads(x) if isinstance(x,str) else x
    for f in d['files']: U[f.get('fileName') or f.get('file_name')]=f['url']
    tok=d.get('nextPageToken') or d.get('next_page_token')
    if not tok: break
miss=[f for f in REF if f not in U]; print('files listed',len(U),'| needed',len(REF),'| missing',len(miss)); assert not miss
fold=lambda f:'pho' if 'phowhisper' in f else 'audio' if 'audio500' in f else 'models' if ('tonecnn' in f or 'vn-tone-mech' in f) else 'clips'
J=[dict(o=fold(f)+'/'+os.path.basename(f),b=r['bytes'],s=r['sha16'],u=U[f]) for f,r in REF.items()]; assert len({j['o'] for j in J})==len(J)
body='''# Private copy of the inputs of the training script (amendment 9). The links are temporary. Every file is checked against size and hash.
import json,os,hashlib,time,urllib.request; from concurrent.futures import ThreadPoolExecutor
J=json.loads(%r); t0=time.time(); say=lambda *a:print(f'[{time.time()-t0:6.0f}s]',*a,flush=True)
def get(j):
    p='/kaggle/working/'+j['o']; os.makedirs(os.path.dirname(p),exist_ok=True)
    for i in range(5):
        try:
            h=hashlib.sha256(); n=0
            with urllib.request.urlopen(urllib.request.Request(j['u'],headers={'User-Agent':'Mozilla/5.0'}),timeout=120) as r,open(p,'wb') as q:
                for b in iter(lambda:r.read(1<<22),b''): q.write(b); h.update(b); n+=len(b)
            assert n==j['b'] and h.hexdigest()[:16]==j['s'],('size or hash differs',n,j['b']); say(j['o'],n//2**20,'MB ok'); return dict(file=j['o'],bytes=n,sha16=j['s'])
        except Exception as e: say(j['o'],'try',i+1,type(e).__name__,str(e)[:120].split('http')[0]); time.sleep(10)
    raise SystemExit('failed: '+j['o'])
with ThreadPoolExecutor(6) as ex: L=list(ex.map(get,J))
json.dump(L,open('/kaggle/working/bundle_files.json','w'),indent=0); say('IMPORT OK',len(L),'files',round(sum(x['bytes'] for x in L)/2**30,2),'GB')
'''%json.dumps(J)
os.makedirs(W+'/kg/bundle2',exist_ok=True); open(W+'/kg/bundle2/bundle2.py','w').write(body); compile(body,'x','exec'); print('script written',len(body)//1024,'KB | first link host',J[0]['u'].split('/')[2])
