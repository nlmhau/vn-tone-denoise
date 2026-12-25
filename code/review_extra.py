# Exploratory analyses for the reply to the independent review (docs/06_review_response.md); stored results only, nothing fixed in advance. usage: review_extra.py <repo root>   -> results/intervention/review_extra.{txt,json}
# 1. Where do the additional word errors fall: on syllables whose tone became harder to classify, or elsewhere? All scored syllables, none selected by what the recogniser did.   2. Tone against vowel by kind of noise (interaction).
# 3. Why is tone accuracy on ViMD low already without noise?   4. PhoWhisper with 8-bit and with half-precision weights.   5. The recovery ratio proposed by the review.   Intervals: 95%, 5,000 resamples of the 19 VIVOS speakers and the 150 FLEURS sentences, seed 0.
import sys,os,json,re,unicodedata as uc,numpy as np,pandas as pd; from collections import defaultdict
RT=sys.argv[1]; sys.path.insert(0,RT+'/code'); import tcommon as tc; J={}; OUT=[]
def say(*a): t=' '.join(str(x) for x in a); print(t); OUT.append(t)
LST=pd.read_csv(RT+'/results/list_500.csv'); viv=(LST.corpus=='vivos').values; SPK=np.where(viv,LST.spk.astype(str),['F%03d'%i for i in range(500)]); names_u=sorted(set(SPK[viv]))+sorted(set(SPK[~viv])); UN=pd.Series(np.arange(len(names_u)),index=names_u)[SPK].values; nv=len(set(SPK[viv])); g=np.random.default_rng(0); DR=np.zeros((5000,len(names_u)),'float32'); DR[:,:nv]=g.multinomial(nv,np.full(nv,1/nv),size=5000); m=len(names_u)-nv; DR[:,nv:]=g.multinomial(m,np.full(m,1/m),size=5000)
def pool(i,x): return np.bincount(UN[i],np.asarray(x,float),len(names_u))                    # sum per unit
def est(f,*S): v=float(f(*[s.sum() for s in S])); b=f(*[DR@s for s in S]); return dict(est=v,lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)))
show=lambda r,k=1:f"{r['est']:+.{k}f} [{r['lo']:+.{k}f}, {r['hi']:+.{k}f}]"; pct=lambda r:f"{r['est']:.0f}% [{r['lo']:.0f}, {r['hi']:.0f}]"
z=np.load(RT+'/results/mechanism/mech_pred.npz'); row=z['row'].astype(int); cn=[str(c) for c in z['conds']]; nm=[str(n) for n in z['names']]; PR=z['pred_clean']; COL=dict(tone=3,onset=4,vowel=5,coda=6); NC=('babble_0','babble_5','env_0','env_5'); at={c:np.flatnonzero(row[:,1]==k) for k,c in enumerate(cn)}; base=row[at['none_99_clean']][:,[0,2]]
for c in cn: at[c]=at[c][np.lexsort((row[at[c],2],row[at[c],0]))]
base=base[np.lexsort((base[:,1],base[:,0]))]; assert all((row[at[c]][:,[0,2]]==base).all() for c in cn); ok=lambda n,c:(PR[at[c],nm.index(n)]==row[at[c],COL[n.split('_')[0]]])
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',uc.normalize('NFC',str(h).lower()))).strip(); WI={i:[n for n,w in enumerate(cl(t).split()) for b,tt in [tc.sp(w)] if tc.SYL.fullmatch(b) and (b[-1] not in 'cpt' and not b.endswith('ch') or tt in('sắc','nặng'))] for i,t in enumerate(LST.txt)}; wi=np.array([WI[i][j] for i,j in base]); FL=np.load(RT+'/results/paper/asr_words.npz')
def right(a,c): D={}; return np.array([(D.setdefault(i,FL[f'{a}|{i}|{c}']))[w] for i,w in zip(base[:,0],wi)])
say('=== 1. All scored syllables (four noise conditions): where do the additional word errors after enhancement fall?')
for p in('dpdfnet2','gtcrn','hc'):
    for a,an in(('zipformer','Zipformer'),('PhoWhisper fp16','PhoWhisper'),('Whisper-large-v3','Whisper-large-v3')):
        lost=[right(a,c+'_noisy').astype(int)-right(a,c+'_'+p).astype(int) for c in NC]; tot=sum(pool(base[:,0],x) for x in lost); ns=len(base)*4; line=[]
        for n,lab in(('tone_B_nat','tone'),('onset_B_nat','onset')):
            q=defaultdict(lambda:[0.,0.])
            for c,x in zip(NC,lost):
                b,e=ok(n,c+'_noisy'),ok(n,c+'_'+p)
                for k,mk in(('worse',b&~e),('same',b==e),('better',~b&e)): q[k][0]=q[k][0]+pool(base[:,0],mk); q[k][1]=q[k][1]+pool(base[:,0],mk*x)
            for k in('worse','same','better'): J[f'1|{p}|{an}|{lab}|{k}']=r=dict(share_of_syllables=100*float(q[k][0].sum())/ns,rate=est(lambda x,y:100*x/y,q[k][1],q[k][0]),share=est(lambda x,y:100*x/y,q[k][1],tot)); line.append(f"{lab} {k}: {r['share_of_syllables']:.0f}% of the syllables, {pct(r['share'])} of the net loss, net loss per 100 {show(r['rate'])}")
        J[f'1|{p}|{an}|net loss per 100']=r=est(lambda x:100*x/ns,tot) if False else dict(est=100*float(tot.sum())/ns); say(f'  {p}, {an}: net loss {r["est"]:.1f} per 100 scored syllables'); [say('      ',l) for l in line]
say('\n=== 2. Share of the loss through noise that DPDFNet2 gives back, tone minus vowel, babble minus environmental noise (variant B, natural training)')
def share(t,cs,p): n=f'{t}_B_nat'; k=lambda c:pool(base[:,0],ok(n,c)); return k('none_99_clean')*len(cs),sum(k(c+'_noisy') for c in cs),sum(k(f'{c}_{p}') for c in cs)
for p in('dpdfnet2','gtcrn','hc'):
    S=[s for cs in(NC[:2],NC[2:]) for t in('tone','vowel') for s in share(t,cs,p)]; f=lambda c1,n1,e1,c2,n2,e2,c3,n3,e3,c4,n4,e4:100*(((e1-n1)/(c1-n1)-(e2-n2)/(c2-n2))-((e3-n3)/(c3-n3)-(e4-n4)/(c4-n4))); J[f'2|{p}|interaction']=r=est(f,*S); sh=[100*(S[k+2].sum()-S[k+1].sum())/(S[k].sum()-S[k+1].sum()) for k in(0,3,6,9)]; J[f'2|{p}|shares']=dict(zip(('babble tone','babble vowel','env tone','env vowel'),map(float,sh))); say(f'  {p}: tone, vowel in babble {sh[0]:.0f}%, {sh[1]:.0f}% | in environmental noise {sh[2]:.0f}%, {sh[3]:.0f}% | interaction {show(r,0)} points')
say('\n=== 3. Tone accuracy (classifier C) without added noise: ViMD against the main test set')
d=pd.read_csv(RT+'/results/replication/rep_tone_syllables.csv.gz'); d=d[(d.cond=='none_99_clean')&d.key.str.startswith('R_')].copy(); V=pd.read_csv(RT+'/results/replication/rep_list.csv').set_index('key'); al=json.load(open(RT+'/results/replication/rep_al.json')); q=[]
for k,v in al.items():
    if k.startswith('R_'): w=[x for x in v['al'] if x]; q.append(dict(key=k,rate=len(w)/(w[-1][-1][1]-w[0][0][0]),score=v['score'],region=V.region[k]))          # aligned words per second; mean log-probability of the forced alignment
q=pd.DataFrame(q); THIRD=['lowest','middle','highest']; q['rate third']=pd.qcut(q.rate,3,labels=THIRD).astype(str); q['alignment third']=pd.qcut(q.score,3,labels=THIRD).astype(str); d=d.merge(q,on='key'); d['ok']=d.C==d.ref; J['3|ViMD']=100*float(d.ok.mean())
o=pd.read_csv(RT+'/results/tone_v2/tone_v2_own_syllables.csv.gz'); o=o[o.cond=='none_99_clean'].assign(ok=lambda x:x.C_clean==x.ref,corpus=lambda x:LST.corpus.values[x.i]); J['3|main set']={k:100*float(x) for k,x in o.groupby('corpus').ok.mean().items()}; r1=lambda D:{k:round(v,1) for k,v in D.items()}; say('  main set by corpus',r1(J['3|main set']),'| ViMD',round(J['3|ViMD'],1))
for c in('region','rate third','alignment third'): J['3|ViMD by '+c]={k:100*float(x) for k,x in d.groupby(c).ok.mean().items()}; say('  ViMD by',c,r1(J['3|ViMD by '+c]))
say('\n=== 4. PhoWhisper-small, WER pooled over the four noise conditions, by precision of the weights'); A=pd.DataFrame(json.load(open(RT+'/results/paper/asr_stats.json')))
for a in('PhoWhisper int8','PhoWhisper fp16'): q=A[(A.asr==a)&(A.scope=='pooled')&(A.measure=='err')].set_index('proc'); J['4|'+a]={p:[float(q.value[p]),float(q['diff'][p]) if p!='noisy' else 0.] for p in('noisy','gtcrn','dpdfnet2','mix50')}; say('  ',a,{p:[round(x,2) for x in v] for p,v in J['4|'+a].items()})
F5=[RT+f'/results/intervention/counts_{q}.csv.gz' for q in('region','source')]
if all(map(os.path.exists,F5)):
    say('\n=== 5. The recovery ratio that the review proposes: (WER enhanced - WER repaired) / (WER enhanced - WER noisy), DPDFNet2, %. 100% = back to the level of noisy speech, more = better than noisy speech')
    dA,dB=(pd.read_csv(q,dtype=dict(key=str)) for q in F5)
    for a,an in(('zip','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3')):
        P={}
        for tag,d in(('A',dA),('B',dB)): x=d[(d.asr==a)&(d.noise!='none')]; P.update({tag+str(k):(pool(y.key.astype(int).values,y.err.values),pool(y.key.astype(int).values,y.n.values)) for k,y in x.groupby('arm')})
        for lab,e,n,k in(('clean pitch','BpEE','BpNN','BpEC'),('clean onsets','AE','AN','AcEO'),('clean rhymes','AE','AN','AcER'),('clean onsets, resynthesised','BpEE','BpNN','BpEEo'),('clean pitch and onsets','BpEE','BpNN','BpECo')):
            J[f'5|{an}|{lab}']=r=est(lambda e1,e0,k1,k0,n1,n0:100*(e1/e0-k1/k0)/(e1/e0-n1/n0),*P[e],*P[k],*P[n]); say(f'   {an}: {lab} {show(r,0)}')
json.dump(J,open(RT+'/results/intervention/review_extra.json','w'),indent=0,ensure_ascii=False); open(RT+'/results/intervention/review_extra.txt','w',encoding='utf-8').write('\n'.join(OUT)+'\n')
