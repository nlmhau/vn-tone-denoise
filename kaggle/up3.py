# up3.py W: pushes the helper notebook xfer3 (first account, private, CPU), waits for it, checks its output through the temporary link and writes the three short scripts for the third account
import sys,os,json,time,subprocess,hashlib,requests; W=sys.argv[1]; sys.path.insert(0,W+'/code'); from kmcp import tool; u=open(W+'/kg/.user').read().strip(); H=json.load(open(W+'/kg/xfer3/hashes.json')); say=lambda *a:print(time.strftime('%T',time.gmtime()),*[str(x).replace(u,'<user>') for x in a],flush=True)
say(subprocess.run([sys.executable,W+'/code/kgo_mcp.py',W,'xfer3','cpu'],capture_output=True,text=True,cwd=W+'/code').stdout.strip()[-300:]); url=None
for i in range(12):
    time.sleep(60 if i==0 else 90); ok,x=tool('get_notebook_session_status',userName=u,kernelSlug='vn-tone-xfer3'); say('status',str(x)[:160])
    if 'COMPLETE' in str(x):
        ok,x=tool('list_notebook_session_output',userName=u,kernelSlug='vn-tone-xfer3',pageSize=50,hasPageSize=True); d=json.loads(x) if isinstance(x,str) else x; url=[f['url'] for f in d['files'] if (f.get('fileName') or f.get('file_name'))=='import3.py'][0]; break
    if 'ERROR' in str(x) or 'CANCEL' in str(x): break
if not url: raise SystemExit('no link')
b=requests.get(url,headers={'User-Agent':'Mozilla/5.0'},timeout=60).content; assert hashlib.sha256(b).hexdigest()==H['import3'],len(b)
P=W+'/kg/xfer3/'; ua="{'User-Agent':'Mozilla/5.0'}"
open(P+'stub_import.py','w').write(f"import urllib.request as q,hashlib\nu='{url}'\ns=q.urlopen(q.Request(u,headers={ua}),timeout=120).read(); assert hashlib.sha256(s).hexdigest()[:16]=='{H['import3'][:16]}'\nexec(compile(s,'import3.py','exec'))\n")
for n in('long2a','ftmx'): open(f'{P}stub_{n}.py','w').write(f"import glob,hashlib\np=sorted(glob.glob('/kaggle/input/**/{n}.py',recursive=True))[0]; s=open(p,'rb').read(); assert hashlib.sha256(s).hexdigest()[:16]=='{H[n][:16]}'\nexec(compile(s,'{n}.py','exec'))\n")
say('ready | link length',len(url),'| stubs',{n:os.path.getsize(f'{P}stub_{n}.py') for n in('import','long2a','ftmx')})
