# Tests J1-J4 of docs/protocol_mechanism.md (amendment 3): joint training of a mixing gate and the recogniser.
# usage: joint_ana.py <repo root> <folder with the unpacked joint_results.zip> [out folder]
import sys,os,json,glob; RR,KF=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else RR+'/results/mechanism'; SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper
from concurrent.futures import ProcessPoolExecutor
def main():
    log=open(OUT+'/joint_stats.txt','w',encoding='utf-8'); J={}
    def say(*a): print(*a); print(*a,file=log)
    REL=dict(zip='zipformer',pho='PhoWhisper fp16',large='Whisper-large-v3'); GATES=('jgate','jtone','jfull'); N={}
    for k,a in REL.items():
        for g in GATES:
            for f in glob.glob(f'{KF}/{k}_{g}_*.jsonl'): N.setdefault(a,{}).update(rd(f))
    for g in('ftn','fte','jfull'):
        for f in glob.glob(f'{KF}/own_{g}_*.jsonl'): N.setdefault('own '+g,{}).update(rd(f))
    c0=rd(glob.glob(KF+'/chk_0.jsonl')[0]); same=sum(cl(h)==cl(S['PhoWhisper fp16'][k]) for k,h in c0.items()); say('new transcripts',{a:len(h) for a,h in N.items()},'| check: 50% mix transcribed again, same transcript',same,'of',len(c0)); J['decoder']=dict(same=same,n=len(c0))
    for g in GATES+('ftn','fte'):
        f=f'{KF}/log_{g}.json'
        if os.path.exists(f): l=json.load(open(f)); J['dev '+g]=l['dev']; J['loss '+g]=[l['loss'][0],np.mean(l['loss'][-50:],0).tolist()]; say(g,'updates',len(l['loss']),'| development loss',{u:{a:{x:round(y,3) for x,y in b.items()} for a,b in v.items()} for u,v in l['dev'].items()})
    old=pd.read_csv(RR+'/results/paper/asr_clips.csv.gz')[['asr','i','noise','snr','proc','n','err']]; Q=[]
    with ProcessPoolExecutor(4) as ex:
        for a,h in N.items():
            for k,q,_ in ex.map(one,sorted(h.items()),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); Q.append((a,int(i),nz,int(sn),p,q[0],q[1]))
    d=pd.concat([old,pd.DataFrame(Q,columns=old.columns)]); B=np.random.default_rng(0).integers(500,size=(5000,500)); viv=(pd.read_csv(RR+'/results/list_500.csv').corpus=='vivos').values
    def cell(a,p,c=None):
        x=d[(d.asr==a)&(d.proc==p)]; x=x if c is None else x[(x.noise==c[0])&(x.snr==c[1])]; g=x.groupby('i')[['err','n']].sum().reindex(range(500)); assert g.notna().all().all(),(a,p); return g.err.values.astype(float),g.n.values.astype(float)
    w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); ci=lambda v:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]; dif=lambda x,y:dict(diff=w(x)-w(y),ci=ci(bs(x)-bs(y))); fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}]"; has=lambda a,p:((d.asr==a)&(d.proc==p)).any(); sgn=lambda r:'below zero' if r['ci'][1]<0 else 'above zero' if r['ci'][0]>0 else 'includes zero'
    say('\nWER, 4 noise conditions pooled')
    for a in list(REL.values())+['own ftn','own fte','own jfull']:
        if a not in N: continue
        C={p:cell(a,p) for p in('clean','noisy','dpdfnet2','mix50','mix75')+GATES if has(a,p)}; J[a]=dict(wer={p:w(t) for p,t in C.items()}); say(f'{a:17s}',' | '.join(f'{p} {w(t):.2f}' for p,t in C.items()))
        for x,y in [(g,b) for g in GATES for b in('mix50','mix75','noisy','dpdfnet2')]+[('jtone','jgate'),('dpdfnet2','noisy'),('mix50','noisy')]:
            if x in C and y in C:
                J[a][f'{x} - {y}']=r=dif(C[x],C[y]); say(f'   {x} minus {y}: {fm(r)}'); r['corpus']={n:w([v[m] for v in C[x]])-w([v[m] for v in C[y]]) for n,m in(('vivos',viv),('fleurs',~viv))}
                r['cond']={f'{n} {s}':dif(cell(a,x,(n,s)),cell(a,y,(n,s))) for n in('babble','env') for s in(0,5)}
    j1={a:J[a]['jgate - mix50'] for a in('PhoWhisper fp16','zipformer')}; v=[sgn(r)=='below zero' for r in j1.values()]; J['J1']=dict(values=j1,result='better in general' if all(v) else 'better only for the recogniser it was trained with' if v[0] else 'no gain over the fixed mix'); say('\nJ1',{a:(fm(r),sgn(r)) for a,r in j1.items()},'->',J['J1']['result'])
    t={k:[] for k in('i','cond','ref','pred')}
    for g in GATES:
        for f in sorted(glob.glob(f'{KF}/tone_{g}_*.npz')): z=np.load(f); [t[k].append(z[k]) for k in t]
    t={k:np.concatenate(x) for k,x in t.items()}; tp=np.array([x.split('_')[2] for x in t['cond']]); m=np.load(RR+'/results/mechanism/mech_pred.npz'); cn=np.array([str(x) for x in m['conds']])[m['row'][:,1]]; nm=[str(x) for x in m['names']]; mp=np.array([x.split('_')[2] for x in cn]); nz=np.array([x.split('_')[0] for x in cn])!='none'; say('\nJ2: tone accuracy of the frozen classifiers, boundaries from clean speech | rows',{g:int((tp==g).sum()) for g in GATES})
    for k,v in enumerate('ABC'):
        ok=t['pred'][:,k]==t['ref']; o=m['pred_clean'][:,nm.index(f'tone_{v}_frozen')]==m['row'][:,3]; ce=lambda ok,i,s:(np.bincount(i[s],ok[s].astype(float),500),np.bincount(i[s],None,500).astype(float)); C={g:ce(ok,t['i'].astype(int),tp==g) for g in GATES if (tp==g).any()}; C.update({p:ce(o,m['row'][:,0].astype(int),(mp==p)&nz) for p in('noisy','mix50','mix75','dpdfnet2')})
        bt=lambda x:100*x[0][B].sum(1)/x[1][B].sum(1); J['tone_'+v]=dict(acc={p:w(x) for p,x in C.items()},**{f'{x} - {y}':dict(diff=w(C[x])-w(C[y]),ci=ci(bt(C[x])-bt(C[y]))) for x in C if x in GATES for y in('mix50','mix75','noisy','dpdfnet2')}); say(v,{p:round(w(x),1) for p,x in C.items()}); [say(f'   {x} minus {y}: {fm(J["tone_"+v][f"{x} - {y}"])}') for x in C if x in GATES for y in('mix50','mix75','noisy')]
    for g in('jgate','jtone'):
        W_=[sgn(J[a][f'{g} - mix50']) for a in('PhoWhisper fp16','zipformer')]; T_=[sgn(J[f'tone_{v}'][f'{g} - mix50']) for v in 'CA']; r=all(x=='below zero' for x in W_) or (all(x!='above zero' for x in W_) and all(x=='above zero' for x in T_)); J['propose '+g]=dict(wer=W_,tone=T_,met=bool(r)); say(f'rule for proposing {g} as a method: WER against the 50% mix (PhoWhisper, Zipformer)',W_,'| tone (C, A)',T_,'->','met' if r else 'not met')
    r=J['own fte']['dpdfnet2 - noisy']; J['J3']=dict(value=r,result=sgn(r)); say('\nJ3, recogniser tuned on clean, noisy and enhanced speech, DPDFNet2 minus noisy:',fm(r),sgn(r),'| tuned on clean and noisy speech:',fm(J['own ftn']['dpdfnet2 - noisy']),'| released:',fm(J['PhoWhisper fp16']['dpdfnet2 - noisy']))
    x,y=cell('own jfull','jfull'),cell('own ftn','noisy'); r=dif(x,y); J['J4']=dict(value=r,result=sgn(r)); say('J4, gate and recogniser trained together against the recogniser tuned on clean and noisy speech, each on its own input:',fm(r),sgn(r)); J['cross']={}
    for n,(a,p),(b,q) in(('fte on DPDFNet2 minus ftn on noisy',('own fte','dpdfnet2'),('own ftn','noisy')),('fte on the 50% mix minus ftn on noisy',('own fte','mix50'),('own ftn','noisy')),('ftn on the 50% mix minus ftn on noisy',('own ftn','mix50'),('own ftn','noisy')),('fte on noisy minus ftn on noisy',('own fte','noisy'),('own ftn','noisy')),('ftn on noisy minus released on noisy',('own ftn','noisy'),('PhoWhisper fp16','noisy')),('ftn on noisy minus released on the 50% mix',('own ftn','noisy'),('PhoWhisper fp16','mix50')),('ftn on clean minus released on clean',('own ftn','clean'),('PhoWhisper fp16','clean')),('fte on clean minus released on clean',('own fte','clean'),('PhoWhisper fp16','clean'))): J['cross'][n]=r=dif(cell(a,p),cell(b,q)); say('  ',n+':',fm(r))
    for g in GATES:
        f=f'{KF}/share_{g}.json'
        if os.path.exists(f): s=json.load(open(f)); q=np.array([x[1] for x in s]); c=np.array([x[0].split('|')[1] for x in s]); J['share '+g]=dict(mean=float(q.mean()),bands=q.mean(0).round(3).tolist(),cond={k:float(q[c==k].mean()) for k in sorted(set(c))}); say(f'{g}: mean share of the enhanced signal {q.mean():.2f}, by condition',{k:round(v,2) for k,v in J["share "+g]['cond'].items()},'| by band (low to high, 8 groups)',[round(float(x),2) for x in q.mean(0).reshape(8,10).mean(1)])
    json.dump(J,open(OUT+'/joint_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
