# Amendment 9 of docs/protocol_mechanism.md: J5 and J6 with four times the training (4,000 updates instead of 1,000) for ftn, fte, dual and late, and what the longer training does to each model.
# usage: long_ana.py <repo root> [folder of the 4,000-update runs] [folder of the 1,000-update two-stream runs] [folder of the 1,000-update single-stream runs] [out folder]
#   defaults: results/mechanism/long, results/mechanism/two, results/mechanism/joint, results/mechanism   -> long_stats.json, long_stats.txt.   Each folder holds run0, run1, run2; run r = seed r.
# Same rules as two_ana.py: errors of a sentence are added over the runs, 5,000 bootstrap samples of the 500 sentences (the same samples for both sides of a difference), and
# "below zero" / "above zero" need an interval without zero and the same sign in every run (amendment 7). J5 uses a 97.5% interval for each arm, everything else 95%.
import sys,os,json,glob,gzip; RR=sys.argv[1]; R_=RR+'/results/mechanism'; av=sys.argv+['']*6; LG,TW,JN,OUT=av[2] or R_+'/long',av[3] or R_+'/two',av[4] or R_+'/joint',av[5] or R_
SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper. Its names (K, L, S, T, REF) must stay as they are
from concurrent.futures import ProcessPoolExecutor
rz=lambda f:{(r:=json.loads(l))['k']:r['hyp'] for l in (gzip.open(f,'rt',encoding='utf-8') if f.endswith('.gz') else open(f,encoding='utf-8')) if l.strip()}
COND=[(n,s) for n in('babble','env') for s in(0,5)]; ARM4=('ftn','fte','dual','late'); OWN=dict(ftn='noisy',fte='mix50',dual='pair',late='pair'); NCL=dict(ftn=6500,fte=6500,dual=4500,late=4500)          # OWN: the test input of each model
def main():
    log=open(OUT+'/long_stats.txt','w',encoding='utf-8'); todo=[]; LOG={}; HAVE={4000:{},1000:{}}
    def say(*a): print(*a); print(*a,file=log)
    for up in(4000,1000):
        for g in ARM4:
            for r in range(3):
                d_=f"{LG if up==4000 else TW if g in('dual','late') else JN}/run{r}"; f=[x for x in(f'{d_}/own_{g}.jsonl.gz',f'{d_}/own_{g}.jsonl') if os.path.exists(x)]
                if not f: continue
                hyp=rz(f[0]); assert len(hyp)==NCL[g],(f[0],len(hyp)); l=json.load(open(f'{d_}/log_{g}.json')); assert l.get('seed',0)==r and len(l['loss'])==up,(d_,g,l.get('seed'),len(l['loss']))
                todo.append((up,r,g,hyp)); LOG[f'{up} {r} {g}']=l; HAVE[up].setdefault(g,[]).append(r)
    say('runs found',HAVE); rows=[]
    with ProcessPoolExecutor(4) as ex:
        for up,r,g,h in todo:
            for k,q,_ in ex.map(one,sorted(h.items()),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); rows.append((up,r,g,int(i),nz,int(sn),p,q[0],q[1],q[2]))
    d=pd.DataFrame(rows,columns=['up','run','arm','i','noise','snr','proc','n','err','cap']); E={}
    for k,x in d.groupby(['up','run','arm','proc','noise','snr']): x=x.sort_values('i'); assert (x.i.values==np.arange(500)).all(),k; E[k]=np.stack([x.err.values,x.n.values,x.cap.values]).astype(float)
    B=np.random.default_rng(0).integers(500,size=(5000,500)); viv=(pd.read_csv(RR+'/results/list_500.csv').corpus=='vivos').values
    def cell(up,R,a,p,c=None,cap=False):
        keys=[k for k in E if k[0]==up and k[1] in R and k[2:4]==(a,p) and c in(None,k[4:])]; assert len(keys)==len(R)*(1 if c or p=='clean' else 4),(up,R,a,p,c,len(keys)); t=sum(E[k] for k in keys); return np.stack([t[2] if cap else t[0],t[1]])
    w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1)
    def full(x,y,level=95.,cap=False):                         # x, y: (updates, arm, signal). Runs: those that both sides have; run r is compared with run r
        R=sorted(set(HAVE[x[0]].get(x[1],[]))&set(HAVE[y[0]].get(y[1],[]))); h=(100-level)/2; cl='clean' in(x[2],y[2]); fx=lambda R,c=None:cell(x[0],R,x[1],x[2],c,cap); fy=lambda R,c=None:cell(y[0],R,y[1],y[2],c,cap)
        def dif(a,b): e=bs(a)-bs(b); return dict(diff=float(w(a)-w(b)),ci=[float(np.percentile(e,h)),float(np.percentile(e,100-h))])
        q=dict(dif(fx(R),fy(R)),level=level,n_runs=len(R),runs=[float(w(fx([r]))-w(fy([r]))) for r in R])
        if not cl: q['cond']={f'{n} {s}':dif(fx(R,(n,s)),fy(R,(n,s))) for n,s in COND}
        q['corpus']={n:float(w(fx(R)[:,s])-w(fy(R)[:,s])) for n,s in(('vivos',viv),('fleurs',~viv))}
        q['result']='below zero' if q['ci'][1]<0 and max(q['runs'])<0 else 'above zero' if q['ci'][0]>0 and min(q['runs'])>0 else 'includes zero'; return q
    fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}] runs "+' '.join(f'{x:+.2f}' for x in r['runs'])+' -> '+r['result']+' | VIVOS '+f"{r['corpus']['vivos']:+.2f} FLEURS {r['corpus']['fleurs']:+.2f}"
    lev=lambda up,a,p:dict(mean=float(w(cell(up,HAVE[up][a],a,p))),runs=[float(w(cell(up,[r],a,p))) for r in HAVE[up][a]])
    SIG=dict(ftn=('clean','noisy','dpdfnet2','mix50'),fte=('clean','noisy','dpdfnet2','mix50'),dual=('clean','nn','pair'),late=('clean','nn','pair')); J=dict(have={str(u):v for u,v in HAVE.items()},wer={str(u):{a:{p:lev(u,a,p) for p in SIG[a]} for a in ARM4 if a in HAVE[u]} for u in HAVE})
    for u in(1000,4000): say(f'\nWER % with {u} updates, mean of the runs, pooled over the four noise conditions:'); [say('  ',a,{p:round(v['mean'],2) for p,v in x.items()}) for a,x in J['wer'][str(u)].items()]
    # the check added with the decision to run: same seed, same start. Development loss before training and training loss of the first update of ftn and fte against the runs of amendment 3
    C={}
    for g in('ftn','fte'):
        for r in range(3):
            a,b=LOG.get(f'4000 {r} {g}'),LOG.get(f'1000 {r} {g}')
            if a and b: v={f'dev before, {s} {k}':(a['dev']['0'][s][k],b['dev']['0'][s][k]) for s in b['dev']['0'] for k in b['dev']['0'][s]}; v['first update']=(a['loss'][0][0],b['loss'][0][0]); C[f'{g} {r}']=dict(max_diff=max(abs(x-y) for x,y in v.values()),first_update=v['first update'],agree=all(round(x,3)==round(y,3) or abs(x-y)<5e-4 for x,y in v.values()))
    J['check']=C; say('\ncheck: same start as the runs with 1,000 updates (three decimals):',{k:(v['agree'],round(v['max_diff'],5)) for k,v in C.items()})
    for up in(1000,4000):
        for a in('dual','late'):
            if not all(x in HAVE[up] for x in(a,'fte','ftn')): continue
            A=dict(J5=full((up,a,'pair'),(up,'fte','mix50'),97.5)); A['J6 nn']=full((up,a,'pair'),(up,a,'nn')); A['J6 ftn']=full((up,a,'pair'),(up,'ftn','noisy')); A['clean']=full((up,a,'clean'),(up,'ftn','clean')); A['J5 capped']=full((up,a,'pair'),(up,'fte','mix50'),97.5,True); J.setdefault(str(up),{})[a]=A
            say(f'\n===== {a}, {up} updates'); [say(f'  {n}:',fm(v)) for n,v in A.items()]
    say('\n===== 4,000 minus 1,000 updates, each model on its own test input and on clean speech (95%)'); J['more']={}
    for a in ARM4:
        if a in HAVE[4000] and a in HAVE[1000]:
            for p in(OWN[a],'clean')+tuple(x for x in SIG[a] if x not in(OWN[a],'clean')): q=full((4000,a,p),(1000,a,p)); q['registered']=p in(OWN[a],'clean'); J['more'].setdefault(a,{})[p]=q; say(f"  {a} on {p}{'' if q['registered'] else ' (not registered)'}:",fm(q))
    V={}
    for a in('dual','late'):
        x=[J.get(str(u),{}).get(a,{}).get('J5',{}).get('result') for u in(1000,4000)]
        V[a]=dict(at_1000=x[0],at_4000=x[1],reading='not complete' if None in x else 'better than the fixed mix at both amounts of training' if x==['below zero']*2 else 'better than the fixed mix at one amount only: depends on the amount of training' if 'below zero' in x else 'not better than the fixed mix at either amount')
    J['verdict']=V; say('\nJ5 at both amounts of training:',json.dumps(V))
    json.dump(J,open(OUT+'/long_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
