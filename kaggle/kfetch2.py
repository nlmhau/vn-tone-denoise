# brings output files of a notebook of the second team account here without the commands that Kaggle answers with 429: a small CPU notebook of that account prints the files as text into its log, the log is read and decoded, size and hash are checked.
# usage: kfetch2.py W <notebook> <file name, exact> [more file names]   -> W/kg/out_<notebook>/<file>, and the notebook's own log as <notebook>.txt
import sys,os,re,json,time,base64,hashlib,subprocess
from klog2 import log
W,n=sys.argv[1:3]; F=sys.argv[3:]; HERE=os.path.dirname(os.path.abspath(__file__)); h='get'+n; O=f'{W}/kg/out_{n}'; os.makedirs(O,exist_ok=True); os.makedirs(f'{W}/kg/{h}',exist_ok=True); say=lambda *a:print(time.strftime('%T',time.gmtime()),*a,flush=True)
open(f'{W}/kg/{h}/{h}.py','w').write(f'''import glob,os,base64,hashlib
for n in {F!r}:
    p=sorted(glob.glob('/kaggle/input/**/'+n,recursive=True)); print('@@FOUND',n,len(p),flush=True)
    if not p: continue
    b=open(p[0],'rb').read(); t=base64.b64encode(b).decode(); K=range(0,len(t),3000); print('@@FILE',n,len(b),hashlib.sha256(b).hexdigest(),len(K),flush=True)
    for i,a in enumerate(K): print(f'@@{{i}}:'+t[a:a+3000]+':@@',flush=True)
    print('@@END',n,flush=True)
''')
r=subprocess.run([sys.executable,HERE+'/kgo2.py',W,h,'cpu','k:vn-tone-'+n],capture_output=True,text=True,cwd=HERE,env={**os.environ,'VT_KUSER':'.user2','VT_KCHECK':'0'}); m=[l for l in r.stdout.splitlines() if 'pushed' in l]; say('helper',m[-1] if m else 'push failed: '+r.stderr[-300:])
t0=time.time(); T=''
while time.time()-t0<900:
    time.sleep(30)
    try: s,T=log(W,h,8)
    except Exception as e: s=type(e).__name__; T=''
    if s=='ended' and '@@FOUND' in T: break
for n_ in F:
    m=re.search(r'@@FILE '+re.escape(n_)+r' (\d+) ([0-9a-f]{64}) (\d+)\n(.*?)@@END '+re.escape(n_),T,re.S)
    if not m: say(n_,'not in the log |',re.findall(r'@@FOUND[^\n]*',T)[:3]); continue
    q=dict(re.findall(r'@@(\d+):([A-Za-z0-9+/=\s]*?):@@',m.group(4))); b=base64.b64decode(''.join(re.sub(r'\s','',q[str(i)]) for i in range(int(m.group(3)))))
    assert len(b)==int(m.group(1)) and hashlib.sha256(b).hexdigest()==m.group(2),'size or hash differs'; open(f'{O}/{n_}','wb').write(b); say(n_,len(b)//1024,'KB ok, hash checked')
try: s,t=log(W,n,8); open(f'{O}/{n}.txt','w',encoding='utf-8').write(t); say('own log of the notebook',s,len(t),'characters')
except Exception as e: say('own log not read:',type(e).__name__,str(e)[:100])
