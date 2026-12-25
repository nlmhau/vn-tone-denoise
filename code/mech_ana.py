# Tests of docs/protocol_mechanism.md. usage: mech_ana.py <repo root> <folder with the unpacked mech_results.zip> [out folder]
import sys,json,re,unicodedata as u,numpy as np,pandas as pd; np.seterr(all='ignore'); ROOT,KG=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else ROOT+'/results/mechanism'; sys.path.insert(0,ROOT+'/code'); import tcommon as c
import os; os.makedirs(OUT,exist_ok=True); log=open(OUT+'/mech_stats.txt','w',encoding='utf-8'); J={}
def say(*a): print(*a); print(*a,file=log)
z=np.load(KG+'/mech_pred.npz'); d=pd.DataFrame(z['row'],columns=['i','c','j','tone','onset','vowel','coda']); cn=z['conds']; d['cond']=cn[d.c]; k=d.cond.str.split('_',expand=True); d['noise'],d['snr'],d['proc']=k[0],k[1].astype(int),k[2]; names=[str(x) for x in z['names']]; TN=[str(x) for x in z['tone_names']]
say('syllable rows',len(d),'| sentences',d.i.nunique(),'| clips',d.groupby(['i','cond']).ngroups,'| rows per condition',sorted(set(d.groupby('cond').size())),'| clips without a usable own alignment',int((z['fail']!='').sum()))
OK={}
for m,n in enumerate(names):
    y=d[n.split('_')[0]].values
    for b in('clean','own'): OK[n,b]=(z['pred_'+b][:,m]==y)
I=np.sort(d.i.unique()); B=__import__('resample').weights(ROOT); assert len(I)==500; PR=['noisy','gtcrn','dpdfnet2','hc','mix25','mix50','mix75','mix50hc']; ENH=['gtcrn','dpdfnet2','hc','mix50','mix50hc']
pos=np.searchsorted(I,d.i.values); NZ=(d.noise!='none').values; proc=d.proc.values
def cell(ok,mask): return np.bincount(pos[mask],ok[mask].astype(float),len(I)),np.bincount(pos[mask],None,len(I)).astype(float)
acc=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*(B@t[0])/(B@t[1]); ci=lambda v:(float(np.percentile(v,2.5)),float(np.percentile(v,97.5)))
f=lambda x,v:f'{x:+.1f} [{ci(v)[0]:+.1f},{ci(v)[1]:+.1f}]'
def pooled(ok,extra=None):
    e=np.ones(len(d),bool) if extra is None else extra
    return {p:cell(ok,(proc==p)&e&(NZ if p!='clean' else True)) for p in ['clean']+PR if ((proc==p)&e).any()}
say('\n######## accuracy (%) of every classifier: clean speech, noisy, enhanced; pooled over the 4 noise conditions, boundaries from clean speech')
rows=[]
for n in names:
    T=pooled(OK[n,'clean']); r=dict(model=n,**{p:round(acc(t),1) for p,t in T.items()}); rows.append(r)
    for p in T:
        q=dict(acc=acc(T[p])); 
        if p not in('clean','noisy'): q.update(diff=acc(T[p])-acc(T['noisy']),ci=ci(bs(T[p])-bs(T['noisy'])))
        J.setdefault('acc',{})[f'{n}|clean|{p}']=q
say(pd.DataFrame(rows).set_index('model').to_string())
for b in('own',):
    for n in names:
        T=pooled(OK[n,b])
        for p in T: 
            q=dict(acc=acc(T[p])); 
            if p not in('clean','noisy'): q.update(diff=acc(T[p])-acc(T['noisy']),ci=ci(bs(T[p])-bs(T['noisy'])))
            J['acc'][f'{n}|own|{p}']=q
say('\nchange against the noisy clips [95% interval], boundaries from clean speech')
for n in names:
    T=pooled(OK[n,'clean']); say(f'{n:16s} noisy {acc(T["noisy"]):5.1f} |',' | '.join(f'{p} {f(acc(T[p])-acc(T["noisy"]),bs(T[p])-bs(T["noisy"]))}' for p in ENH if p in T))
say('\n######## M1: tone, variant C, trained without enhanced speech: DPDFNet2 minus noisy')
for n in('tone_C_nat','tone_B_nat','tone_A_nat','tone_C_frozen'):
    for b in('clean','own'):
        T=pooled(OK[n,b]); v=bs(T['dpdfnet2'])-bs(T['noisy']); x=acc(T['dpdfnet2'])-acc(T['noisy']); say(f'{n:14s} boundaries {b:5s}',f(x,v),'(M1, primary)' if (n,b)==('tone_C_nat','clean') else '')
        if (n,b)==('tone_C_nat','clean'): J['M1']=dict(diff=x,ci=ci(v),met=ci(v)[0]>0); say('   ->','MET' if ci(v)[0]>0 else 'NOT MET')
for s,m in [(f'{a} {b} dB',(d.noise==a).values&(d.snr==b).values) for a in('babble','env') for b in(0,5)]:
    T=pooled(OK['tone_C_nat','clean'],m); J.setdefault('M1_cond',{}).update({f'{s}|{p}':dict(noisy=acc(T['noisy']),diff=acc(T[p])-acc(T['noisy']),ci=ci(bs(T[p])-bs(T['noisy']))) for p in('gtcrn','dpdfnet2','hc') if p in T}); say(f'  tone_C_nat {s}: noisy {acc(T["noisy"]):.1f} |',' | '.join(f'{p} {f(acc(T[p])-acc(T["noisy"]),bs(T[p])-bs(T["noisy"]))}' for p in('gtcrn','dpdfnet2','hc') if p in T))
say('\n######## M2: tone against segments. Share of the noise loss recovered = (enhanced - noisy)/(clean - noisy), %')
for v in 'BC':
    for r in('nat','multi'):
        say(f'\nvariant {v}, training {r}')
        N={t:(f'tone_{v}_frozen' if (t,r)==('tone','multi') else f'{t}_{v}_{r}') for t in('tone','onset','vowel','coda')}; T={t:pooled(OK[n,'clean']) for t,n in N.items()}
        for p in ENH:
            if p not in T['tone']: continue
            sh={t:100*(acc(T[t][p])-acc(T[t]['noisy']))/(acc(T[t]['clean'])-acc(T[t]['noisy'])) for t in N}; bb={t:100*(bs(T[t][p])-bs(T[t]['noisy']))/(bs(T[t]['clean'])-bs(T[t]['noisy'])) for t in N}
            pp={t:(acc(T[t][p])-acc(T[t]['noisy']),bs(T[t][p])-bs(T[t]['noisy'])) for t in N}; mark=(v,r,p)==('B','nat','dpdfnet2')
            say(f'  {p:9s} change, points:',' | '.join(f'{t} {f(*pp[t])}' for t in N)); say(f'  {"":9s} share recovered:',' | '.join(f'{t} {sh[t]:.0f}% [{ci(bb[t])[0]:.0f},{ci(bb[t])[1]:.0f}]' for t in N)); q={}
            for t in('onset','vowel','coda'): w=bb['tone']-bb[t]; q[t]=dict(diff=sh['tone']-sh[t],ci=ci(w)); 
            say(f'  {"":9s} tone minus:',' | '.join(f'{t} {q[t]["diff"]:+.0f} [{q[t]["ci"][0]:+.0f},{q[t]["ci"][1]:+.0f}]' for t in q),'(M2, primary)' if mark else ''); J.setdefault('M2',{})[f'{v}|{r}|{p}']=dict(points={t:dict(diff=pp[t][0],ci=ci(pp[t][1])) for t in N},share={t:dict(v=sh[t],ci=ci(bb[t])) for t in N},tone_minus=q,noisy={t:acc(T[t]['noisy']) for t in N},clean={t:acc(T[t]['clean']) for t in N},enh={t:acc(T[t][p]) for t in N})
            if mark: J['M2_met']=all(q[t]['ci'][0]>0 for t in q); say('   ->','MET' if J['M2_met'] else 'NOT MET',f"with intervals over {os.environ.get('VT_UNIT','speaker')}s"+('' if os.environ.get('VT_UNIT') else '; with intervals over sentences, as the plan of this test said: see results/paper/unit_compare.txt'))
say('\n######## M3: dual view. Mean of the class probabilities from the noisy and from the enhanced clip, frozen classifiers, boundaries from the clip itself')
key=d.i.values.astype(int)*100+0; idx={p:d.index[(d.proc==p)&(d.noise!='none')].values for p in PR if (d.proc==p).any()}; K_=['i','noise','snr','j']; base=d.loc[idx['noisy'],K_].reset_index(drop=True)
order={p:d.loc[ix].reset_index().merge(base.reset_index().rename(columns={'index':'o'}),on=K_).sort_values('o')['index'].values for p,ix in idx.items()}
miss=[p for p,o in order.items() if len(o)!=len(base)]; order={p:o for p,o in order.items() if p not in miss}
if miss: say('WARNING, incomplete processings left out:',miss)
for p,o in order.items(): assert (d.loc[o,K_].values==base.values).all()
ps=np.searchsorted(I,base.i.values); y=d.loc[order['noisy'],'tone'].values; cc=lambda ok,m=None:(np.bincount(ps if m is None else ps[m],(ok if m is None else ok[m]).astype(float),len(I)),np.bincount(ps if m is None else ps[m],None,len(I)).astype(float))
for v in 'CAB':
    m=TN.index(f'tone_{v}_frozen')
    for b in('own','clean'):
        Q=z['prob_'+b][:,m].astype('float32'); A={p:cc(Q[o].argmax(1)==y) for p,o in order.items()}; s=[]
        for e in('dpdfnet2','hc','gtcrn'):
            if e not in order: continue
            ok=(Q[order['noisy']]+Q[order[e]]).argmax(1)==y; D=cc(ok); v1=bs(D)-bs(A[e]); x1=acc(D)-acc(A[e]); s.append(f'{e} alone {acc(A[e]):.1f}, dual {acc(D):.1f}: {f(x1,v1)}'); J.setdefault('M3',{})[f'{v}|{b}|{e}']=dict(alone=acc(A[e]),dual=acc(D),noisy=acc(A['noisy']),diff=x1,ci=ci(v1),vs_noisy=acc(D)-acc(A['noisy']),vs_noisy_ci=ci(bs(D)-bs(A['noisy'])))
            if (v,b,e)==('C','own','dpdfnet2'):
                J['M3_met']=ci(v1)[0]>0
                for nz,sn in [(a,q) for a in('babble','env') for q in(0,5)]:
                    mk=((base.noise==nz)&(base.snr==sn)).values; a1,a2=cc(ok,mk),cc(Q[order[e]].argmax(1)==y,mk); a0=cc(Q[order['noisy']].argmax(1)==y,mk); J['M3'][f'cond|{nz}|{sn}']=dict(noisy=acc(a0),alone=acc(a2),dual=acc(a1),diff=acc(a1)-acc(a2),ci=ci(bs(a1)-bs(a2)))
        say(f'variant {v}, boundaries {b}: noisy {acc(A["noisy"]):.1f} |',' | '.join(s),'(M3, primary)' if (v,b)==('C','own') else '')
        if (v,b)==('C','own'): say('   ->','MET' if J['M3_met'] else 'NOT MET'); [say('     ',q,{a:round(w,1) if not isinstance(w,tuple) else tuple(round(t,1) for t in w) for a,w in J['M3'][q].items()}) for q in J['M3'] if q.startswith('cond')]
e=np.load(KG+'/mech_dev.npz'); m=e['meta']; yd=e['tone']; q=pd.DataFrame(m,columns=['u','c','j']); q['r']=range(len(q)); a=q[q.c==1].merge(q[q.c==3],on=['u','j']); P=e['prob_C'].astype('float32'); r0,r1=a.r_x.values,a.r_y.values; yy=yd[r0]
say('development set, variant C (syllables with both versions:',len(a),') | noisy',round(100*(P[r0].argmax(1)==yy).mean(),1),'| dpdfnet2',round(100*(P[r1].argmax(1)==yy).mean(),1),'| dual view',round(100*((P[r0]+P[r1]).argmax(1)==yy).mean(),1)); J['M3_dev']=dict(noisy=float(100*(P[r0].argmax(1)==yy).mean()),alone=float(100*(P[r1].argmax(1)==yy).mean()),dual=float(100*((P[r0]+P[r1]).argmax(1)==yy).mean()),n=len(a))
if 'mix25' in idx:
    say('\n######## S1: tone accuracy by weight of the enhanced signal (DPDFNet2), boundaries from clean speech')
    for n in('tone_C_frozen','tone_A_frozen','tone_B_frozen','tone_C_nat','tone_B_nat'): T=pooled(OK[n,'clean']); say(f'{n:14s}',{w:round(acc(T[p]),1) for w,p in ((0,'noisy'),(25,'mix25'),(50,'mix50'),(75,'mix75'),(100,'dpdfnet2'))})
try:
    Q=json.load(open(KG+'/mech_quality_hc.json')); s=pd.DataFrame([dict(cond=k.split('|')[1],stoi=v[0],pesq=v[1]) for k,v in Q.items()]); g=s.groupby('cond').agg(['mean','count']); say('\n######## S3: STOI and wide-band PESQ of the HarmoChrono clips'); say(g.round(3).to_string()); J['quality']={k:dict(stoi=float(w.stoi.mean()),pesq=float(w.pesq.mean()),n=len(w)) for k,w in s.groupby('cond')}
except Exception as x: say('quality file not used',repr(x)[:100])
# S4: the same words on two machines
W=ROOT+'/results/paper/asr_words.npz'
if os.path.exists(W):
    fl=np.load(W); cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip(); L=pd.read_csv(ROOT+'/results/list_500.csv'); WI={}
    for i,t in enumerate(L.txt): WI[i]=[n for n,w in enumerate(cl(t).split()) for b,tt in [c.sp(w)] if c.SYL.fullmatch(b) and (b[-1] not in 'cpt' and not b.endswith('ch') or tt in('sắc','nặng'))]
    cnt=d.groupby('i').j.max()+1; badi=[i for i in I if len(WI[i])!=cnt[i]]; say('\n######## S4: reference syllables by what the recogniser does with them. Sentences whose word index could not be matched:',badi)
    bi,bn,bs_,bj=[base[x].values for x in K_]; wi=np.array([WI[i][j] for i,j in zip(bi,bj)]); MO=['tone_C_frozen','tone_B_nat','onset_B_nat','vowel_B_nat','coda_B_nat']
    for a in('zipformer','PhoWhisper fp16','Whisper-large-v3'):
        F={}
        for p in('noisy','gtcrn','dpdfnet2','hc'):
            if f'{a}|{bi[0]}|{bn[0]}_{bs_[0]}_{p}' in fl.files:
                D={}; r=[]
                for i,n,s,w in zip(bi,bn,bs_,wi):
                    kk=f'{a}|{i}|{n}_{s}_{p}'
                    if kk not in D: D[kk]=fl[kk]
                    r.append(D[kk][w])
                F[p]=np.array(r)
        for p in F:
            if p=='noisy' or p not in order: continue
            for nm,mk in(('right on noisy, wrong on enhanced',F['noisy']&~F[p]),('wrong on noisy, right on enhanced',~F['noisy']&F[p])):
                s=[]
                for n in MO:
                    o=OK[n,'clean']; x0,x1=cc(o[order['noisy']],mk),cc(o[order[p]],mk); v=bs(x1)-bs(x0); s.append(f'{n} {acc(x0):.1f}->{acc(x1):.1f} ({f(acc(x1)-acc(x0),v)})'); J.setdefault('S4',{})[f'{a}|{p}|{"lost" if nm.startswith("right") else "gained"}|{n}']=dict(n=int(mk.sum()),noisy=acc(x0),enh=acc(x1),diff=acc(x1)-acc(x0),ci=ci(v))
                say(f'{a}, {p}: {nm}, {int(mk.sum())} syllables |',' | '.join(s))
json.dump(J,open(OUT+'/mech_stats.json','w'),indent=0,default=float); log.close()
