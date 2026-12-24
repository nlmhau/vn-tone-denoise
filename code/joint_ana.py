# Tests J1-J4 of docs/protocol_mechanism.md (amendments 3, 6 and 7): joint training of a mixing gate and the recogniser, one or several training runs.
# usage: joint_ana.py <repo root> <folder of run 0[,folder of run 1,...]> [out folder]
#   a folder is either the unpacked joint_results.zip of a run or what the repository keeps of it: code/joint_ana.py . results/mechanism/joint/run0,results/mechanism/joint/run1,results/mechanism/joint/run2
# Several runs: errors of each sentence are averaged over the runs. "below zero" / "above zero" need an interval without zero and the same sign in every run.
import sys,os,json,glob; RR=sys.argv[1]; RUNS_=sys.argv[2].split(','); OUT=sys.argv[3] if len(sys.argv)>3 else RR+'/results/mechanism'; SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper
from concurrent.futures import ProcessPoolExecutor
import gzip
fl=lambda d_,stem,ext:sorted(glob.glob(f'{d_}/{stem}_[0-9]*.{ext}'))+sorted(glob.glob(f'{d_}/{stem}.{ext}*'))          # the parts found in an unpacked joint_results.zip, or the single file kept in the repository
rz=lambda f:{(r:=json.loads(l))['k']:r['hyp'] for l in (gzip.open(f,'rt',encoding='utf-8') if f.endswith('.gz') else open(f,encoding='utf-8')) if l.strip()}
REL=dict(zip='zipformer',pho='PhoWhisper fp16',large='Whisper-large-v3'); GATES=('jgate','jtone','jfull'); COND=[(n,s) for n in('babble','env') for s in(0,5)]; ZK='zip again'      # ZK: Zipformer transcripts of the known signals made on Kaggle (amendment 4)
def main():
    log=open(OUT+'/joint_stats.txt','w',encoding='utf-8')
    def say(*a): print(*a); print(*a,file=log)
    # ---- transcripts and error counts per sentence
    todo=[]; dev={}
    for r,K in enumerate(RUNS_):
        N={}
        for k,a in REL.items():
            for g in GATES:
                for f in fl(K,f'{k}_{g}','jsonl'): N.setdefault(a,{}).update(rz(f))
        for g in('ftn','fte','jfull'):
            for f in fl(K,f'own_{g}','jsonl'): N.setdefault('own '+g,{}).update(rz(f))
        c0={}; [c0.update(rz(f)) for f in fl(K,'chk','jsonl')]; assert c0,K; same=sum(cl(h)==cl(S['PhoWhisper fp16'][k]) for k,h in c0.items()); say(f'run {r}: transcripts',{a:len(h) for a,h in N.items()},'| 50% mix transcribed again, same transcript',same,'of',len(c0))
        for g in GATES+('ftn','fte'):
            f=f'{K}/log_{g}.json'
            if os.path.exists(f): l=json.load(open(f)); assert l.get('seed',0)==r,(f,l.get('seed')); dev[f'{r} {g}']=l['dev']; say(f'   {g}: updates',len(l['loss']),'| development loss',{u:{a:{x:round(y,3) for x,y in b.items()} for a,b in v.items()} for u,v in l['dev'].items()})
        todo+=[(r,a,h) for a,h in N.items()]
    zk={x['k']:x['hyp'] for x in map(json.loads,gzip.open(RR+'/results/mechanism/large75/large75_zip.jsonl.gz','rt',encoding='utf-8'))}; todo.append((-1,ZK,zk)); Q=[]
    with ProcessPoolExecutor(4) as ex:
        for r,a,h in todo:
            for k,q,_ in ex.map(one,sorted(h.items()),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); Q.append((r,a,int(i),nz,int(sn),p,q[0],q[1])); (Q.append((r,ZK)+Q[-1][2:]) if a=='zipformer' else None)
    old=pd.read_csv(RR+'/results/paper/asr_clips.csv.gz')[['asr','i','noise','snr','proc','n','err']]; old.insert(0,'run',-1); d=pd.concat([old,pd.DataFrame(Q,columns=old.columns)]); E={}
    for k,x in d.groupby(['run','asr','proc','noise','snr']): x=x.sort_values('i'); assert (x.i.values==np.arange(500)).all(),k; E[k]=np.stack([x.err.values,x.n.values]).astype(float)
    # ---- tone: correct syllables per sentence
    TN={}; m=np.load(RR+'/results/mechanism/mech_pred.npz'); cn=np.array([str(x) for x in m['conds']])[m['row'][:,1]]; nm=[str(x) for x in m['names']]; mp=np.array([x.split('_')[2] for x in cn]); nz=np.array([x.split('_')[0] for x in cn])!='none'; ct=lambda ok,i,s:np.stack([np.bincount(i[s],ok[s].astype(float),500),np.bincount(i[s],None,500).astype(float)])
    for k,v in enumerate('ABC'):
        o=m['pred_clean'][:,nm.index(f'tone_{v}_frozen')]==m['row'][:,3]
        for p in('noisy','mix50','mix75','dpdfnet2'): TN[-1,v,p]=ct(o,m['row'][:,0].astype(int),(mp==p)&nz)
        for r,K in enumerate(RUNS_):
            for g in GATES:
                Z=[np.load(f) for f in fl(K,f'tone_{g}','npz')]
                if Z: ok=np.concatenate([z['pred'][:,k]==z['ref'] for z in Z]); i=np.concatenate([z['i'] for z in Z]).astype(int); assert len(ok)==TN[-1,v,'noisy'][1].sum(),(r,g,len(ok)); TN[r,v,g]=ct(ok,i,slice(None))
    B=np.random.default_rng(0).integers(500,size=(5000,500)); viv=(pd.read_csv(RR+'/results/list_500.csv').corpus=='vivos').values; w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); dif=lambda x,y:dict(diff=float(w(x)-w(y)),ci=[float(np.percentile(bs(x)-bs(y),q)) for q in(2.5,97.5)])
    def stat(runs):
        J={}; R=(-1,)+tuple(runs); has=lambda a,p:any((r,a,p)==k[:3] for r in R for k in E)
        def cell(a,p,c=None): K=[k for k in E if k[0] in R and k[1:3]==(a,p) and c in(None,k[3:])]; assert K,(a,p,c); return sum(E[k] for k in K)
        for a in list(REL.values())+[ZK,'own ftn','own fte','own jfull']:
            C={p:cell(a,p) for p in('clean','noisy','dpdfnet2','mix50','mix75')+GATES if has(a,p)}; J[a]=dict(wer={p:float(w(t)) for p,t in C.items()})
            for x,y in [(g,b) for g in GATES for b in('mix50','mix75','noisy','dpdfnet2')]+[('jtone','jgate'),('dpdfnet2','noisy'),('mix50','noisy'),('mix50','dpdfnet2')]:
                if x in C and y in C: J[a][f'{x} - {y}']=q=dif(C[x],C[y]); q['corpus']={n:float(w(C[x][:,s])-w(C[y][:,s])) for n,s in(('vivos',viv),('fleurs',~viv))}; q['cond']={f'{n} {s}':dif(cell(a,x,(n,s)),cell(a,y,(n,s))) for n,s in COND}
        for v in 'ABC': C={p:sum(TN[r,v,p] for r in R if (r,v,p) in TN) for p in('noisy','mix50','mix75','dpdfnet2')+GATES if any((r,v,p) in TN for r in R)}; J['tone_'+v]=dict(acc={p:float(w(x)) for p,x in C.items()},**{f'{x} - {y}':dif(C[x],C[y]) for x in GATES if x in C for y in('mix50','mix75','noisy','dpdfnet2')})
        J['J3']=J['own fte']['dpdfnet2 - noisy']; J['J4']=dif(cell('own jfull','jfull'),cell('own ftn','noisy')); P_='PhoWhisper fp16'
        J['cross']={f'{n[4:]} on {p} minus {m_[4:] if m_!=P_ else "released"} on {q}':dif(cell(n,p),cell(m_,q)) for n,p,m_,q in(('own fte','dpdfnet2','own ftn','noisy'),('own fte','mix50','own ftn','noisy'),('own ftn','mix50','own ftn','noisy'),('own fte','noisy','own ftn','noisy'),('own ftn','noisy',P_,'noisy'),('own ftn','noisy',P_,'mix50'),('own fte','mix50',P_,'mix50'),('own ftn','clean',P_,'clean'),('own fte','clean',P_,'clean'),('own jfull','clean',P_,'clean'),('own jfull','jfull',P_,'mix50'),('own jfull','jfull','own ftn','mix50'),('own jfull','jfull','own fte','mix50'),('own fte','dpdfnet2','own ftn','dpdfnet2'),('own fte','dpdfnet2',P_,'dpdfnet2'))}
        for n,x,y in(('fte on dpdfnet2 minus ftn on noisy',('own fte','dpdfnet2'),('own ftn','noisy')),('fte on mix50 minus ftn on noisy',('own fte','mix50'),('own ftn','noisy'))): J['cross'][n]['cond']={f'{c_[0]} {c_[1]}':dif(cell(*x,c_),cell(*y,c_)) for c_ in COND}
        d2=lambda x1,y1,x2,y2:dict(diff=float(w(x1)-w(y1)-w(x2)+w(y2)),ci=[float(np.percentile(bs(x1)-bs(y1)-bs(x2)+bs(y2),q)) for q in(2.5,97.5)]); J['J3 change']=d2(cell('own fte','dpdfnet2'),cell('own fte','noisy'),cell(P_,'dpdfnet2'),cell(P_,'noisy'))          # exploratory: is the rise smaller than for the released model?
        cp=lambda t:np.stack([np.minimum(t[0],t[1]),t[1]])          # exploratory: errors of a sentence capped at its number of words, clip by clip, so that invented text cannot decide a result
        def ccell(a,p): K=[k for k in E if k[0] in R and k[1:3]==(a,p)]; return sum(cp(E[k]) for k in K)
        J['capped']={n:dif(ccell(*x),ccell(*y)) for n,x,y in(('J1 PhoWhisper',(P_,'jgate'),(P_,'mix50')),('jtone PhoWhisper',(P_,'jtone'),(P_,'mix50')),('J3',('own fte','dpdfnet2'),('own fte','noisy')),('J3 released',(P_,'dpdfnet2'),(P_,'noisy')),('J4',('own jfull','jfull'),('own ftn','noisy')),('ftn on mix50 minus ftn on noisy',('own ftn','mix50'),('own ftn','noisy')))}
        return J
    J=stat(range(len(RUNS_))); one_=[stat([r]) for r in range(len(RUNS_))] if len(RUNS_)>1 else []
    def walk(x,Y):                                               # adds the values of the single runs to every difference
        for k,v in x.items():
            if isinstance(v,dict): (v.update(runs=[y[k]['diff'] for y in Y if k in y]) if 'diff' in v and Y else None); walk(v,[y[k] for y in Y if k in y])
    walk(J,one_); J['runs']=len(RUNS_); J['dev']=dev; fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}]"+(' runs '+' '.join(f'{x:+.2f}' for x in r['runs']) if r.get('runs') else '')
    ans=lambda r:'below zero' if r['ci'][1]<0 and max(r.get('runs') or [-1])<0 else 'above zero' if r['ci'][0]>0 and min(r.get('runs') or [1])>0 else 'includes zero'
    def anz(k): a,b=(ans(J[x][k]) for x in('zipformer',ZK)); return a if a==b and J['zipformer'][k]['diff']*J[ZK][k]['diff']>0 else 'includes zero'          # amendment 4: against the stored and against the new transcripts of the 50% mix
    say('\nWER, 4 noise conditions pooled, mean of',len(RUNS_),'training run(s)')
    for a in list(REL.values())+[ZK,'own ftn','own fte','own jfull']:
        say(f'{a:17s}',' | '.join(f'{p} {v:.2f}' for p,v in J[a]['wer'].items())); [say(f'   {k}: {fm(v)} |',{c:f"{q['diff']:+.2f} [{q['ci'][0]:+.2f},{q['ci'][1]:+.2f}]" for c,q in v['cond'].items()} if k.endswith(('- mix50','- noisy')) else '',{n:round(z,2) for n,z in v['corpus'].items()}) for k,v in J[a].items() if k!='wer']
    j1={a:J[a]['jgate - mix50'] for a in('PhoWhisper fp16','zipformer',ZK)}; b=[ans(j1['PhoWhisper fp16'])=='below zero',anz('jgate - mix50')=='below zero']; J['J1']=dict(values=j1,answer=[ans(j1['PhoWhisper fp16']),anz('jgate - mix50')],result='better in general' if all(b) else 'better only for the recogniser it was trained with' if b[0] else 'no gain over the fixed mix'); say('\nJ1',{a:fm(r) for a,r in j1.items()},'->',J['J1']['answer'],J['J1']['result'])
    say('\nJ2: tone accuracy of the frozen classifiers, boundaries from clean speech'); [(say(v,{p:round(x,1) for p,x in J['tone_'+v]['acc'].items()}),[say(f'   {k}: {fm(q)}') for k,q in J['tone_'+v].items() if k!='acc']) for v in 'CAB']
    for g in('jgate','jtone'):
        W_=[ans(J['PhoWhisper fp16'][f'{g} - mix50']),anz(f'{g} - mix50')]; T_=[ans(J[f'tone_{v}'][f'{g} - mix50']) for v in 'CA']; r=all(x=='below zero' for x in W_) or (all(x!='above zero' for x in W_) and all(x=='above zero' for x in T_)); J['propose '+g]=dict(wer=W_,tone=T_,met=bool(r)); say(f'rule for proposing {g} as a method: WER against the 50% mix (PhoWhisper, Zipformer)',W_,'| tone (C, A)',T_,'->','met' if r else 'not met')
    for k in('J3','J4'): J[k]=dict(value=J[k],result=ans(J[k]))
    say('\nJ3, recogniser tuned on clean, noisy and enhanced speech, DPDFNet2 minus noisy:',fm(J['J3']['value']),J['J3']['result'],'| tuned on clean and noisy speech:',fm(J['own ftn']['dpdfnet2 - noisy']),'| released:',fm(J['PhoWhisper fp16']['dpdfnet2 - noisy']))
    say('   exploratory, the rise after tuning on enhanced speech minus the rise for the released model:',fm(J['J3 change']))
    say('J4, gate and recogniser trained together against the recogniser tuned on clean and noisy speech, each on its own input:',fm(J['J4']['value']),J['J4']['result']); [say('  ',k+':',fm(v),{c_:fm(q) for c_,q in v['cond'].items()} if 'cond' in v else '') for k,v in J['cross'].items()]
    say('\nexploratory: the same differences with the errors of every clip capped at its number of words'); [say('  ',k+':',fm(v)) for k,v in J['capped'].items()]
    for g in GATES:
        H=[]
        for K in RUNS_:
            f=f'{K}/share_{g}.json'; f2=f'{K}/share_{g}.npz'; q=None          # share of the enhanced signal per clip and mel band: as written by the notebook, or as kept in the repository
            if os.path.exists(f): s=json.load(open(f)); q=np.array([x[1] for x in s]); c=np.array([x[0].split('|')[1] for x in s])
            elif os.path.exists(f2): z=np.load(f2); q=z['q'].astype(float); c=np.array([str(x).split('|')[1] for x in z['k']])
            if q is not None: H.append((q.mean(0),{str(k):float(q[c==k].mean()) for k in sorted(set(c))}))
        if H: q=np.mean([h[0] for h in H],0); J['share '+g]=dict(mean=float(q.mean()),runs=[float(h[0].mean()) for h in H],bands=q.round(3).tolist(),cond={k:float(np.mean([h[1][k] for h in H])) for k in H[0][1]}); say(f'{g}: mean share of the enhanced signal {q.mean():.2f}, runs',[round(x,2) for x in J["share "+g]['runs']],'| by condition',{k:round(v,2) for k,v in J["share "+g]['cond'].items()},'| by band (low to high, 8 groups)',[round(float(x),2) for x in q.reshape(8,10).mean(1)])
    json.dump(J,open(OUT+'/joint_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
