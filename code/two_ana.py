# Tests J5 and J6 of docs/protocol_mechanism.md (amendment 8): two-stream recognisers that read the noisy and the enhanced signal together.
# 'dual' = early fusion (both spectrograms into the first layer), 'late' = late fusion (both signals through the encoder, the decoder attends to both). Three training runs each.
# usage: two_ana.py <repo root> [folders of the two-stream runs, comma separated] [folders of the joint-training runs, comma separated] [out folder]
#   defaults: results/mechanism/two/run0..2, results/mechanism/joint/run0..2, results/mechanism   -> two_stats.json, two_stats.txt
# Run r of a two-stream arm is compared with run r (same seed) of the single-stream models. Errors of a sentence are added over the runs.
# "below zero" / "above zero" need an interval without zero and the same sign in every run (amendment 7). J5 uses a 97.5% interval for each arm (two arms), everything else 95%.
import sys,os,json,glob,gzip; RR=sys.argv[1]; dflt=lambda n:','.join(f'{RR}/results/mechanism/{n}/run{r}' for r in range(3))
TW=(sys.argv[2] if len(sys.argv)>2 else dflt('two')).split(','); JN=(sys.argv[3] if len(sys.argv)>3 else dflt('joint')).split(','); OUT=sys.argv[4] if len(sys.argv)>4 else RR+'/results/mechanism'
SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper. Its names (K, L, S, T, REF) must stay as they are
from concurrent.futures import ProcessPoolExecutor
parts_=lambda d_,stem:sorted(glob.glob(f'{d_}/{stem}_[0-9]*.jsonl'))+sorted(glob.glob(f'{d_}/{stem}.jsonl*'))          # the parts of an unpacked zip, or the single file kept in the repository
rz=lambda f:{(r:=json.loads(l))['k']:r['hyp'] for l in (gzip.open(f,'rt',encoding='utf-8') if f.endswith('.gz') else open(f,encoding='utf-8')) if l.strip()}
COND=[(n,s) for n in('babble','env') for s in(0,5)]
def main():
    assert len(TW)==len(JN); NR=len(TW); log=open(OUT+'/two_stats.txt','w',encoding='utf-8'); todo=[]; LOG={}
    def say(*a): print(*a); print(*a,file=log)
    for r,(a,b) in enumerate(zip(TW,JN)):
        for g in('dual','late'):
            hyp={}; [hyp.update(rz(f)) for f in parts_(a,'own_'+g)]; f=f'{a}/log_{g}.json'; l=json.load(open(f)) if os.path.exists(f) else {}
            if l: assert l.get('seed')==r,(f,l.get('seed')); LOG[f'{r} {g}']={k:l[k] for k in('dev','streams','decoder','skipped') if k in l}
            if hyp: assert len(hyp)==500*9,(a,g,len(hyp)); todo.append((r,g,hyp))
            say(f'run {r} {g}: transcripts',len(hyp),'| updates',len(l.get('loss',[])),'| decoder',l.get('decoder'),'| streams',l.get('streams'),'| skipped:',l.get('skipped'))
        for g in('ftn','fte'):
            hyp={}; [hyp.update(rz(f)) for f in parts_(b,'own_'+g)]; assert len(hyp)==6500,(b,g,len(hyp)); todo.append((r,g,hyp))
    rows=[]
    with ProcessPoolExecutor(4) as ex:
        for r,g,h in todo:
            for k,q,_ in ex.map(one,sorted(h.items()),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); rows.append((r,g,int(i),nz,int(sn),p,q[0],q[1],q[2]))
    d=pd.DataFrame(rows,columns=['run','arm','i','noise','snr','proc','n','err','cap']); E={}
    for k,x in d.groupby(['run','arm','proc','noise','snr']): x=x.sort_values('i'); assert (x.i.values==np.arange(500)).all(),k; E[k]=np.stack([x.err.values,x.n.values,x.cap.values]).astype(float)
    ARMS=[g for g in('dual','late') if all((r,g,'pair','env',0) in E for r in range(NR))]; B=np.random.default_rng(0).integers(500,size=(5000,500)); viv=(pd.read_csv(RR+'/results/list_500.csv').corpus=='vivos').values
    def cell(R,a,p,c=None,cap=False):
        keys=[k for k in E if k[0] in R and k[1:3]==(a,p) and c in(None,k[3:])]; assert len(keys)==len(R)*(1 if c or p=='clean' else 4),(R,a,p,c,len(keys)); t=sum(E[k] for k in keys); return np.stack([t[2] if cap else t[0],t[1]])
    w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1)
    def dif(x,y,level=95.): h=(100-level)/2; e=bs(x)-bs(y); return dict(diff=float(w(x)-w(y)),ci=[float(np.percentile(e,h)),float(np.percentile(e,100-h))],level=level)
    ALL=list(range(NR))
    def full(fx,fy,level=95.,cond=True):                         # fx, fy: functions (runs, condition) -> cell
        q=dif(fx(ALL,None),fy(ALL,None),level); q['runs']=[float(w(fx([r],None))-w(fy([r],None))) for r in ALL]
        if cond: q['cond']={f'{n} {s}':dict(dif(fx(ALL,(n,s)),fy(ALL,(n,s)),level),runs=[float(w(fx([r],(n,s)))-w(fy([r],(n,s)))) for r in ALL]) for n,s in COND}
        q['corpus']={n:float(w(fx(ALL,None)[:,s])-w(fy(ALL,None)[:,s])) for n,s in(('vivos',viv),('fleurs',~viv))}; q['result']='below zero' if q['ci'][1]<0 and max(q['runs'])<0 else 'above zero' if q['ci'][0]>0 and min(q['runs'])>0 else 'includes zero'; return q
    c_=lambda a,p,cap=False:(lambda R,c:cell(R,a,p,c if p!='clean' else None,cap))
    J=dict(runs=NR,arms=ARMS,log=LOG,single={a:{p:float(w(cell(ALL,a,p))) for p in('clean','noisy','dpdfnet2','mix50')} for a in('ftn','fte')})
    fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}] runs "+' '.join(f'{x:+.2f}' for x in r['runs'])+' -> '+r['result']
    say('\nsingle-stream models, WER % pooled over the four noise conditions, mean of',NR,'runs:',{a:{p:round(v,2) for p,v in x.items()} for a,x in J['single'].items()})
    for a in ARMS:
        A=dict(wer={p:float(w(cell(ALL,a,p))) for p in('clean','nn','pair')},wer_runs={p:[float(w(cell([r],a,p))) for r in ALL] for p in('clean','nn','pair')},wer_cond={f'{n} {s}':{p:float(w(cell(ALL,a,p,(n,s)))) for p in('nn','pair')} for n,s in COND})
        A['J5']=full(c_(a,'pair'),c_('fte','mix50'),97.5)                                    # registered: against the single-stream recogniser on the fixed 50% mix
        A['J6 nn']=full(c_(a,'pair'),c_(a,'nn')); A['J6 ftn']=full(c_(a,'pair'),c_('ftn','noisy'))        # registered: is the enhanced stream used, and is it worth more than noisy speech alone
        A['clean']=full(c_(a,'clean'),c_('ftn','clean'),cond=False)                           # registered: cost on clean speech
        A['other']={n:full(c_(a,p),c_(b,q)) for n,p,b,q in(('pair minus fte on dpdfnet2','pair','fte','dpdfnet2'),('pair minus fte on noisy','pair','fte','noisy'),('pair minus ftn on mix50','pair','ftn','mix50'),('nn minus ftn on noisy','nn','ftn','noisy'))}     # not registered
        A['capped']={n:full(c_(a,p,True),c_(b,q,True),lv,cond=False) for n,p,b,q,lv in(('J5','pair','fte','mix50',97.5),('J6 nn','pair',a,'nn',95.),('J6 ftn','pair','ftn','noisy',95.))}          # exploratory: errors of a clip capped at its number of words
        J[a]=A; say(f'\n===== {a}: WER % clean {A["wer"]["clean"]:.2f} | (noisy, noisy) {A["wer"]["nn"]:.2f} | (noisy, DPDFNet2) {A["wer"]["pair"]:.2f} | by run',{p:[round(x,2) for x in v] for p,v in A['wer_runs'].items()})
        say('J5, (noisy, DPDFNet2) minus the single-stream recogniser on the 50% mix, 97.5% interval:',fm(A['J5'])); say('   by condition',{k:f"{v['diff']:+.2f} [{v['ci'][0]:+.2f},{v['ci'][1]:+.2f}]" for k,v in A['J5']['cond'].items()},'| by corpus',{k:round(v,2) for k,v in A['J5']['corpus'].items()})
        say('J6, (noisy, DPDFNet2) minus (noisy, noisy), same model:',fm(A['J6 nn'])); say('   by condition',{k:f"{v['diff']:+.2f} [{v['ci'][0]:+.2f},{v['ci'][1]:+.2f}]" for k,v in A['J6 nn']['cond'].items()})
        say('J6, (noisy, DPDFNet2) minus the recogniser tuned on clean and noisy speech, on noisy speech:',fm(A['J6 ftn'])); say('clean speech in both streams minus the recogniser tuned on clean and noisy speech:',fm(A['clean']))
        for n,v in A['other'].items(): say(f'   not registered, {n}:',fm(v))
        for n,v in A['capped'].items(): say(f'   exploratory, capped errors, {n}:',fm(v))
    json.dump(J,open(OUT+'/two_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
