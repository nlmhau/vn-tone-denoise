# Shared by two_ana.py and long_ana.py: reads the transcripts of the tuned recognisers (amendments 3 and 8 to 10 of docs/protocol_mechanism.md), counts errors as in the paper and compares models.
# Rules (amendment 7 and the reading rules after amendment 9): the errors of a sentence are added over the runs, run r is compared with run r, and only seeds that every term has are used;
#   5,000 bootstrap samples of the 500 sentences, the same samples for every term; a benefit needs an interval without zero AND the same sign in every run, a cost needs the interval alone; one run gives no call.
import sys,os,json,glob,gzip; ROOT_=sys.argv[1]; SD=os.path.dirname(os.path.abspath(__file__))
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper. Its names (K, L, S, T, REF) must stay as they are
from concurrent.futures import ProcessPoolExecutor
COND=[(n,s) for n in('babble','env') for s in(0,5)]; ARM=('ftn','fte','ftm','dual','late'); OWN=dict(ftn='noisy',fte='mix50',ftm='mix50',dual='pair',late='pair')          # OWN: the test input of each model
SIG={**dict.fromkeys(('ftn','fte','ftm'),('clean','noisy','dpdfnet2','mix50')),**dict.fromkeys(('dual','late'),('clean','nn','pair'))}; NCL={**dict.fromkeys(('ftn','fte','ftm'),6500),**dict.fromkeys(('dual','late'),4500)}
rz=lambda f:{(r:=json.loads(l))['k']:r['hyp'] for l in (gzip.open(f,'rt',encoding='utf-8') if f.endswith('.gz') else open(f,encoding='utf-8')) if l.strip()}
parts_=lambda d_,stem:sorted(glob.glob(f'{d_}/{stem}_[0-9]*.jsonl'))+sorted(glob.glob(f'{d_}/{stem}.jsonl*'))          # the parts of an unpacked zip, or the single file kept in the repository
class Runs:
    def __init__(s,dirs,say,need,incomplete=False):
        """dirs: (updates, arm) -> folder that holds run0, run1, run2. need: the (updates, arm) pairs that must have three seeds"""
        s.have={}; s.log={}; s.skip={}; s.say=say; todo=[]; bad=[]
        for (up,g),d_ in dirs.items():
            for r in range(3):
                q=f'{d_}/run{r}'; hyp={}; [hyp.update(rz(f)) for f in parts_(q,'own_'+g)]; f=f'{q}/log_{g}.json'; l=json.load(open(f)) if os.path.exists(f) else {}
                if l: assert l.get('seed',0)==r,(f,l.get('seed')); s.log[up,g,r]=l
                if l.get('skipped'): s.skip[up,g,r]=l['skipped']
                if not hyp: continue
                assert len(hyp)==NCL[g],(q,g,len(hyp)); assert len(l.get('loss',[]))==up,(f,'updates',len(l.get('loss',[]))); todo.append((up,r,g,hyp)); s.have.setdefault((up,g),[]).append(r)
        for k in dirs:
            n=len(s.have.get(k,[]))
            if n<3: (bad if k in need or n else []).append(f'{k[1]} with {k[0]} updates: runs {s.have.get(k,[])}'+''.join(f' | run {r} not trained: {s.skip[k+(r,)]}' for r in range(3) if k+(r,) in s.skip))
        if bad and not incomplete: raise SystemExit('NOT ANALYSED, runs are missing (use --incomplete if they failed for good): '+'; '.join(bad))
        for b in bad: say('INCOMPLETE:',b)
        rows=[]
        with ProcessPoolExecutor(4) as ex:
            for up,r,g,h in todo:
                for k,q,_ in ex.map(one,sorted(h.items()),chunksize=200): i,c=k.split('|'); nz,sn,p=c.split('_'); rows.append((up,r,g,int(i),nz,int(sn),p,q[0],q[1],q[2]))
        d=pd.DataFrame(rows,columns=['up','run','arm','i','noise','snr','proc','n','err','cap']); s.E={}
        for k,x in d.groupby(['up','run','arm','proc','noise','snr']): x=x.sort_values('i'); assert (x.i.values==np.arange(500)).all(),k; s.E[k]=np.stack([x.err.values,x.n.values,x.cap.values]).astype(float)
        s.B=np.random.default_rng(0).integers(500,size=(5000,500)); v=(pd.read_csv(ROOT_+'/results/list_500.csv').corpus=='vivos').values; s.sub=dict(all=np.ones(500,bool),vivos=v,fleurs=~v); s.memo={}
    def cell(s,up,a,p,R,c=None,cap=False,sub='all'):               # errors and words of the 500 sentences, added over the runs R and the noise conditions
        keys=[k for k in s.E if k[0]==up and k[1] in R and k[2:4]==(a,p) and c in(None,k[4:])]; assert len(keys)==len(R)*(1 if c or p=='clean' else 4),(up,a,p,R,c,len(keys)); t=sum(s.E[k] for k in keys); return np.stack([t[2] if cap else t[0],t[1]])*s.sub[sub]
    def wer(s,*a,**k): t=s.cell(*a,**k); return float(100*t[0].sum()/t[1].sum())
    def boot(s,up,a,p,R,c=None,cap=False,sub='all'):
        k=(up,a,p,tuple(R),c,cap,sub)
        if k not in s.memo: t=s.cell(up,a,p,R,c,cap,sub); s.memo[k]=100*t[0][s.B].sum(1)/t[1][s.B].sum(1)
        return s.memo[k]
    def full(s,terms,level=95.,cap=False,detail=True):              # terms: (sign, updates, arm, signal), for example a difference of two models or the change of a difference
        R=sorted(set.intersection(*[set(s.have.get(t[1:3],[])) for t in terms])); h=(100-level)/2
        if not R: return None
        def dif(R,**k): e=sum(g*s.boot(u,a,p,R,cap=cap,**k) for g,u,a,p in terms); return dict(diff=float(sum(g*s.wer(u,a,p,R,cap=cap,**k) for g,u,a,p in terms)),ci=[float(np.percentile(e,h)),float(np.percentile(e,100-h))])
        q=dict(dif(R),level=level,seeds=R,n_runs=len(R),runs=[float(sum(g*s.wer(u,a,p,[r],cap=cap) for g,u,a,p in terms)) for r in R],wer=[s.wer(u,a,p,R,cap=cap) for _,u,a,p in terms])
        if detail and all(t[3]!='clean' for t in terms): q['cond']={f'{n} {v}':dif(R,c=(n,v)) for n,v in COND}          # not registered as tests
        if detail: q['corpus']={n:dif(R,sub=n) for n in('vivos','fleurs')}                                              # exploratory
        lo,hi=q['ci']; ex='below zero' if hi<0 else 'above zero' if lo>0 else 'includes zero'; same=max(q['runs'])<0 or min(q['runs'])>0
        q['interval']=ex; q['result']='no call (one run)' if len(R)<2 else ex if ex=='includes zero' or same else 'includes zero'; q['disagree']=ex!='includes zero' and not same; return q
def fm(q):
    if q is None: return 'not available'
    return f"{q['diff']:+.2f} [{q['ci'][0]:+.2f},{q['ci'][1]:+.2f}] ({q['level']:g}%) runs "+' '.join(f'{x:+.2f}' for x in q['runs'])+' -> '+q['result']+(' (the interval excludes zero, the runs disagree in sign: counts as includes zero)' if q['disagree'] else '')+(f" | {q['n_runs']} OF 3 RUNS, seeds {q['seeds']}" if q['n_runs']<3 else '')
def det(q): lv=f"{q['level']:g}%"; g=lambda x:' | '.join(f"{k} {v['diff']:+.2f} [{v['ci'][0]:+.2f},{v['ci'][1]:+.2f}]" for k,v in x.items()); return (f"by condition (not registered, {lv}): "+g(q['cond'])+' || ' if 'cond' in q else '')+f"by corpus (exploratory, {lv}): "+g(q['corpus'])
def tests(D,up,say):
    """J5, J6, J7, clean speech and the comparisons that are not registered, for every two-stream arm with `up` updates; and the control arm of amendment 10"""
    J={}; has=lambda g:(up,g) in D.have
    for a in('dual','late'):
        if not has(a): say(f'\n===== {a}, {up} updates: no run'); continue
        t=lambda p,b,q:[(1,up,a,p),(-1,up,b,q)]; A={}
        A['wer']={p:D.wer(up,a,p,D.have[up,a]) for p in SIG[a]}; A['wer_runs']={p:[D.wer(up,a,p,[r]) for r in D.have[up,a]] for p in SIG[a]}; A['wer_cond']={f'{n} {v}':{p:D.wer(up,a,p,D.have[up,a],c=(n,v)) for p in('nn','pair')} for n,v in COND}
        A['J5']=D.full(t('pair','fte','mix50'),97.5); A['J6 nn']=D.full(t('pair',a,'nn')); A['J6 ftn']=D.full(t('pair','ftn','noisy')); A['clean']=D.full(t('clean','ftn','clean')); A['J7']=D.full(t('pair','ftm','mix50'),97.5)
        A['other']={n:D.full(t(p,b,q)) for n,p,b,q in(('pair minus fte on dpdfnet2','pair','fte','dpdfnet2'),('pair minus fte on noisy','pair','fte','noisy'),('pair minus ftn on mix50','pair','ftn','mix50'),('nn minus ftn on noisy','nn','ftn','noisy'))}
        A['capped']={n:D.full(t(p,b,q),lv,cap=True,detail=False) for n,p,b,q,lv in(('J5','pair','fte','mix50',97.5),('J6 nn','pair',a,'nn',95.),('J6 ftn','pair','ftn','noisy',95.),('J7','pair','ftm','mix50',97.5))}; J[a]=A
        say(f'\n===== {a}, {up} updates: WER % clean {A["wer"]["clean"]:.2f} | (noisy, noisy) {A["wer"]["nn"]:.2f} | (noisy, DPDFNet2) {A["wer"]["pair"]:.2f} | by run',{p:[round(x,2) for x in v] for p,v in A['wer_runs'].items()})
        for n,k in(('J5, (noisy, DPDFNet2) minus the recogniser tuned with enhanced speech on the 50% mix','J5'),('J6, (noisy, DPDFNet2) minus (noisy, noisy), same model','J6 nn'),('J6, (noisy, DPDFNet2) minus the recogniser tuned on clean and noisy speech, on noisy speech','J6 ftn'),('J7, (noisy, DPDFNet2) minus the recogniser tuned on the mix, on the 50% mix','J7')):
            say(f'{n}:',fm(A[k])); A[k] and say('     ',det(A[k]))
        q=A['clean']; say('clean speech in both streams minus the recogniser tuned on clean and noisy speech:',fm(q),'| COST: the interval lies above zero' if q and q['interval']=='above zero' else '| no cost by the interval')
        for n,v in A['other'].items(): say(f'   not registered, {n}:',fm(v))
        for n,v in A['capped'].items(): say(f'   exploratory, capped errors, {n}:',fm(v))
    if has('ftm'):
        A=dict(wer={p:D.wer(up,'ftm',p,D.have[up,'ftm']) for p in SIG['ftm']}); t=lambda p,b,q:[(1,up,'ftm',p),(-1,up,b,q)]; A['ftm minus fte, mix50']=D.full(t('mix50','fte','mix50')); A['ftm minus ftn, clean']=D.full(t('clean','ftn','clean')); A['other']={'ftm minus ftn, both on mix50':D.full(t('mix50','ftn','mix50'))}; J['ftm']=A
        say(f'\n===== control ftm (tuned on clean speech and the 50% mix), {up} updates'); [say(f'{n}:',fm(A[n])) for n in('ftm minus fte, mix50','ftm minus ftn, clean')]; say('     ',det(A['ftm minus fte, mix50'])); [say(f'   not registered, {n}:',fm(v)) for n,v in A['other'].items()]
    return J
def head(D,ups,say):                                              # what was found: runs, decoder, stream weights, development loss; the machine check of every notebook; WER levels
    for (up,g,r),l in sorted(D.log.items(),key=lambda x:(x[0][0],ARM.index(x[0][1]),x[0][2])):
        if up in ups: say(f'{up} updates, {g}, run {r}: transcripts',NCL[g] if r in D.have.get((up,g),[]) else 0,*(['| decoder',l.get('decoder'),'| streams',l.get('streams')] if g in('dual','late') else []),*(['| NOT TRAINED:',l['skipped']] if 'skipped' in l else []))
    say(); W_={}
    for up in ups:
        say(f'WER % with {up} updates, mean of the runs, pooled over the four noise conditions:'); W_[str(up)]={}
        for g in ARM:
            if (up,g) in D.have: W_[str(up)][g]={p:dict(mean=D.wer(up,g,p,D.have[up,g]),runs=[D.wer(up,g,p,[r]) for r in D.have[up,g]]) for p in SIG[g]}; say('  ',g,{p:round(v['mean'],2) for p,v in W_[str(up)][g].items()},'| seeds',D.have[up,g])
    return W_
def machine(folders,say):                                         # every notebook transcribes the 200 clips of the machine check again with the released model
    o={}
    for f in sorted(x for d_ in folders for x in glob.glob(f'{d_}/run[0-9]/chk*.jsonl*')): c=rz(f); k='/'.join(f.split('/')[-3:]); o[k]=[sum(cl(h)==cl(S['PhoWhisper fp16'][q]) for q,h in c.items()),len(c)]
    say('machine check, 50% mix transcribed again with the released model, same transcript as in the main run:',{k:f'{a} of {b}' for k,(a,b) in o.items()}); return o
