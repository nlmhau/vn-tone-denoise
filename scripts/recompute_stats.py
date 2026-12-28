# Recomputes every statistics file from the raw results kept in the repository, in a temporary copy, and compares each number with the stored file.
# usage: recompute_stats.py [repo root]      about 2 minutes on 4 cores; prints ALL OK, or the files that differ and the scripts that failed (exit code 1)
# Why it exists: when the intervals were moved from sentences to speakers (25 December 2026), mech_ana.py stopped halfway because paper_asr.py was writing a file it reads; nobody noticed, and an old file stayed in place.
# So: a script counts as run only if it ends with exit code 0 and has written its file anew, and scripts that read the output of others start after them.
import sys,os,json,gzip,glob,math,shutil,subprocess,tempfile,time
from concurrent.futures import ThreadPoolExecutor
R=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '.'); T=tempfile.mkdtemp(prefix='restats_'); C=T+'/repo'; [shutil.copytree(f'{R}/{d}',f'{C}/{d}') for d in('code','results')]; M=C+'/results/mechanism'
def spread(d):                                            # the unpacked form of the Kaggle outputs, which three of the scripts expect
    o=f'{T}/{d}'; os.makedirs(o)
    for f in glob.glob(f'{M}/{d}/{d}_*'):
        b=os.path.basename(f)[len(d)+1:]; s,e=b.split('.',1); shutil.copyfileobj((gzip.open if e.endswith('.gz') else open)(f,'rb'),open(f"{o}/{s}_0.{e.removesuffix('.gz')}",'wb'))
    return o
J=','.join(f'{M}/joint/run{r}' for r in range(3)); FI,SP,LA=map(spread,('fill','split','large75'))
STAGES=[[('paper_asr.py',[C],'paper/asr_stats.json'),('paper_tone.py',[C],'paper/tone_stats.json')],
 [('mech_ana.py',[C,M],'mechanism/mech_stats.json'),('mech_extra.py',[C,M],'mechanism/mech_extra.json'),('enc_ana.py',[C,M+'/enc'],'mechanism/enc_stats.json'),('fill_ana.py',[C,FI],'mechanism/fill_stats.json'),('split_ana.py',[C,SP,M,LA],'mechanism/split_stats.json'),('large75_ana.py',[C,LA,M]+([M+'/joint/run0'] if glob.glob(M+'/joint/run0/zip_j*.jsonl') else []),'mechanism/large75_stats.json'),('joint_ana.py',[C,J],'mechanism/joint_stats.json'),('two_ana.py',[C],'mechanism/two_stats.json'),('long_ana.py',[C],'mechanism/long_stats.json'),('rep_ana.py',[C],'replication/rep_stats.json'),('iv_ana.py',[C],'intervention/iv_stats.json'),('review_extra.py',[C],'intervention/review_extra.json'),('onset_extra.py',[C],'intervention/onset_extra.json'),('eval_extra.py',[C],'paper/eval_extra.json')],
 [('by_noise.py',[C],'mechanism/by_noise.json')]]
bad=[]
def run(job):
    s,a,out=job; f=f'{C}/results/{out}'; os.path.exists(f) and os.remove(f); t=time.time(); p=subprocess.run([sys.executable,f'{C}/code/{s}',*a],cwd=C,capture_output=True,text=True,env={**os.environ,'OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'}); ok=p.returncode==0 and os.path.exists(f)
    if not ok: bad.append(s); print('FAILED',s,p.returncode,'|',(p.stderr or p.stdout).strip().split('\n')[-1][:300],flush=True)
    return s,ok,time.time()-t
def cells(x,p,o):
    if isinstance(x,dict): [cells(v,f'{p}/{k}',o) for k,v in x.items()]
    elif isinstance(x,list): [cells(v,f'{p}/{i}',o) for i,v in enumerate(x)]
    else: o[p]=x
    return o
num=lambda x:isinstance(x,(int,float)) and not isinstance(x,bool); same=lambda x,y:x==y or (num(x) and num(y) and (math.isclose(x,y,rel_tol=1e-6,abs_tol=1e-6) or (x!=x and y!=y))); tot=0
for S in STAGES:
    with ThreadPoolExecutor(max(1,(os.cpu_count() or 2)//2)) as ex: done=list(ex.map(run,S))
    for (s,ok,t),(_,_,out) in zip(done,S):
        if not ok: continue
        a,b=(cells(json.load(open(f'{q}/results/{out}')),'',{}) for q in(R,C)); d=[k for k in b if k not in a or not same(a[k],b[k])]; gone=[k for k in a if k not in b]; tot+=len(b)-len(d); part=s in('enc_ana.py','large75_ana.py')          # not kept in the repository: the probes of the lower layers, and the Zipformer transcripts of the learned mixes from the second machine
        if d or(gone and not part): bad.append(out)
        print(f"{'OK  ' if not d and(part or not gone) else 'DIFF'} {out:36s} {len(b):6d} numbers, {len(d)} differ{f', {len(gone)} cannot be recomputed from the files kept here' if gone else ''}   {t:.0f} s",*d[:3],flush=True)
shutil.rmtree(T); print(tot,'numbers recomputed and equal'); print('ALL OK' if not bad else 'NOT OK: '+', '.join(map(str,bad))); sys.exit(bool(bad))
