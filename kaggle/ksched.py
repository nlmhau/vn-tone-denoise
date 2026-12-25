# Runs the remaining notebooks on the two Kaggle accounts of the project team with ONE request at a time: asks for the state of each running notebook in turn (one question per 45 s, so 90 s per account),
# brings the results here when a notebook ends, and starts the next job when a GPU slot is free (at most two GPU notebooks per account).
# usage: ksched.py W [dry]      state: W/kg/sched.json (written after every change, read at start)      log: W/kg/sched.log (lines with EVENT are the ones that matter)
import sys,os,re,json,time,subprocess
W=sys.argv[1]; DRY=len(sys.argv)>2; HERE=os.path.dirname(os.path.abspath(__file__)); SF=W+('/kg/sched_dry.json' if DRY else '/kg/sched.json'); LF=W+('/kg/sched_dry.log' if DRY else '/kg/sched.log'); rd=lambda f:open(f'{W}/kg/{f}').read().strip(); uA,uB=rd('.user'),rd('.user2')
NOW=time.time; hhmm=lambda:time.strftime('%H:%M',time.gmtime(NOW())); mask=lambda s:str(s).replace(uB,'<user2>').replace(uA,'<user>')
def say(*a):
    l=time.strftime('%T',time.gmtime(NOW()))+' '+' '.join(mask(x) for x in a); print(l,flush=True); open(LF,'a').write(l+'\n')
SRC='vn-tone-audio500 vn-tone-phowhisper-small k:vn-tone-tonecnn k:vn-tone-mech k:vn-tone-jmix0 k:vn-tone-jmix1 k:vn-tone-jmix2 k:vn-tone-jmix3'.split()
JOB=dict(rep=dict(gpu=0,h=2,out=['rep_results.zip']),two1=dict(gpu=1,h=1.4,out=['joint_results.zip']),two2=dict(gpu=1,h=1.4,out=['joint_results.zip']),
         repg=dict(gpu=1,h=1.5,out=['rep_asr.zip'],dep='rep',only='1',src=['vn-tone-phowhisper-small','k:vn-tone-rep']),
         **{f'long{r}a':dict(gpu=1,h=3.1,out=['joint_results.zip'],src=SRC) for r in '012'},**{f'long{r}b':dict(gpu=1,h=5.4 if r!='0' else 4.9,out=['joint_results.zip'],src=SRC) for r in '012'},ftmx=dict(gpu=1,h=3.0,out=['joint_results.zip'],src=SRC))
if os.path.exists(W+'/kg/jobs.json') and not DRY: JOB=json.load(open(W+'/kg/jobs.json'))          # later rounds: the jobs are listed in this file (gpu, h, out; for a queued job also src, only, dep = list of jobs)
deps=lambda j:[j['dep']] if isinstance(j.get('dep'),str) else j.get('dep') or []
if os.path.exists(SF): S=json.load(open(SF))
else: S=dict(run={'1':dict(rep=0,two1=0,two2=0),'2':dict(long0b=0,long0a=0)},queue=['repg','long1b','long2b','long1a','long2a'],done={},hold_until='12:15')
save=lambda:json.dump(S,open(SF,'w'),indent=0)
def cmd(a,env=None,t=900):
    if DRY: return 'pushed version 1 (dry)'
    r=subprocess.run([sys.executable]+a,capture_output=True,text=True,cwd=HERE,env={**os.environ,'KAGGLE_USERNAME':uA,**(env or {})},timeout=t); return '\n'.join(l for l in (r.stdout+'\n'+r.stderr[-400:]).splitlines() if l.strip())
def status(acc,n):
    if DRY: return DRYSTAT(acc,n)
    try:
        if acc=='1': from kmcp import tool; ok,x=tool('get_notebook_session_status',userName=uA,kernelSlug='vn-tone-'+n); m=re.search(r'"status":\s*"(\w+)"',str(x)); return m.group(1) if m else 'unclear: '+mask(str(x)[:100])
        import kw2; return kw2.status(uB,n)
    except Exception as e: return 'call failed: '+type(e).__name__
def quota():
    if DRY: return 15.
    try: from kmcp import tool; ok,x=tool('get_accelerator_quota'); x=x if isinstance(x,str) else json.dumps(x); return float(re.search(r'"gpu_quota".*?"time_used":\s*"([\d.]+)s"',x,re.S).group(1))/3600
    except Exception as e: say('quota not read',type(e).__name__); return None
def fetch(acc,n):
    if DRY: return True
    os.makedirs(f'{W}/kg/out_{n}',exist_ok=True)
    for i in range(4):
        if acc=='1': pat='|'.join('^'+re.escape(f)+'$' for f in JOB[n]['out']); o=cmd([HERE+'/kget_mcp.py',W,n,pat])
        else: o=cmd([HERE+'/kfetch2.py',W,n]+JOB[n]['out'],t=1500)
        if all(os.path.exists(f'{W}/kg/out_{n}/{f}') for f in JOB[n]['out']): return True
        say(n,'results not here yet, try',i+1,'|',o[-200:].replace('\n',' / ')); time.sleep(120)
    if acc=='1': say(n,'partial results:',cmd([HERE+'/kget_mcp.py',W,n,'^joint_partial.zip$'])[-200:].replace('\n',' / '))
    else: say(n,'partial results:',cmd([HERE+'/kfetch2.py',W,n,'joint_partial.zip'],t=1500)[-200:].replace('\n',' / '))
    return False
def push(acc,n):
    g='gpu' if JOB[n]['gpu'] else 'cpu'
    if acc=='1': return cmd([HERE+'/kgo_mcp.py',W,n,g]+JOB[n]['src'])
    return cmd([HERE+'/kgo2.py',W,n,g]+(JOB[n].get('src') if JOB[n].get('only')=='2' else ['k:vn-tone-bundle2']),env={'VT_KUSER':'.user2','VT_KCHECK':'0'})
def fill():
    for acc in('1','2'):
        while sum(JOB[n]['gpu'] for n in S['run'][acc])<2 and S['queue']:
            pick=None
            for n in S['queue']:
                j=JOB[n]; ready=all(S['done'].get(d)=='COMPLETE' for d in deps(j))
                if j.get('only',acc)!=acc: continue
                if not ready:
                    if hhmm()<S['hold_until'] and any(S['done'].get(d) is None for d in deps(j)): break          # keep the slot for the job that comes first, for a limited time
                    continue
                if acc=='1' and n.startswith(('long','ftm')):
                    q=quota(); need=j['h']+sum(max(0.,JOB[m]['h']-(NOW()-(t or NOW()))/3600) for m,t in S['run'][acc].items() if JOB[m]['gpu'])+(JOB['repg']['h'] if 'repg' in S['queue'] else 0)
                    if q is None or q+need>29.3: say('account 1: not enough GPU hours left for',n,'| used',q and round(q,1),'needed',round(need,1)); continue
                pick=n; break
            if not pick: break
            o=push(acc,pick); ok='pushed version' in o and 'error  |' in o.replace('error None |','error  |') or "ok True" in o or DRY
            say('EVENT' if not ok else '','account',acc,'start',pick,'|',o.splitlines()[-1][:260] if o else 'no answer')
            if not ok: S.setdefault('failed_push',{}); S['failed_push'][pick]=S['failed_push'].get(pick,0)+1; save(); return                        # try again in the next round
            S['queue'].remove(pick); S['run'][acc][pick]=NOW(); save()
if __name__=='__main__':
    last={}; k=0; bad={}
    say('start | running',{a:list(v) for a,v in S['run'].items()},'| queue',S['queue'],'| done',S['done'])
    while any(S['run'].values()) or S['queue']:
        acc=('1','2')[k%2]; k+=1; R=list(S['run'][acc])
        if R:
            n=R[(k//2)%len(R)]; s=status(acc,n)
            if s!=last.get(n): say('account',acc,n,s); last[n]=s
            if s=='RUNNING' and not S['run'][acc][n]: S['run'][acc][n]=NOW(); save()
            if s.startswith(('COMPLETE','ERROR','CANCEL')):
                got=fetch(acc,n) if s.startswith('COMPLETE') else False
                if not s.startswith('COMPLETE') and not DRY: say(cmd([HERE+'/klog2.py',W,n,f'{W}/kg/fail_{n}.txt'])[-200:] if acc=='2' else cmd([HERE+'/kget_mcp.py',W,n,'^none$'])[-200:])
                S['done'][n]='COMPLETE' if s.startswith('COMPLETE') else s; del S['run'][acc][n]; save(); say('EVENT account',acc,n,s,'| results here:',got)
        fill()
        if not any(S['run'].values()) and S['queue']: say('EVENT nothing runs, but the queue is not empty:',S['queue'])
        time.sleep(0.01 if DRY else 45)
    say('EVENT all jobs ended',S['done'])
