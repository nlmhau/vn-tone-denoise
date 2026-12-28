# Analyses added after the evaluation of 28 December 2026 (docs/08_evaluation.md). All of them are exploratory: they were written when every result was known.
# usage: eval_extra.py <repo root>   -> results/paper/eval_extra.{json,txt}     about 20 s
# (a) The voices of the babble: all babble of the project is drawn from the 361 recordings of the development part of Vietnamese FLEURS (code/run.py, code/prep5.py); results/paper/babble_pool.csv lists them with the sex given by the corpus.
# (b) Every main contrast for men and women as speakers of the test sentences: WER and tone accuracy on the main test and on ViMD with added noise, and the key contrasts of the interventions.
# (c) The share of the rise in WER that remains when both signals carry the clean pitch contour, against the rise between the untouched clips (the registered estimate divides by the rise between the resynthesised clips).
# (d) The gain in tone accuracy with the tone classifier that the first plan named (results/results_500.jsonl); the paper reports classifier C, chosen later.
# Intervals: 95%, 5,000 paired resamples, seed 0. For (b) units (VIVOS speakers, FLEURS sentences, ViMD recordings) are drawn within corpus and sex; for (c) and (d) as in resample.py.
import sys,json,re,unicodedata,numpy as np,pandas as pd; from concurrent.futures import ProcessPoolExecutor; ROOT=sys.argv[1]; sys.path.insert(0,ROOT+'/code'); import resample as rsm; R=ROOT+'/results/'; J={}; OUT=[]
def say(*a): t=' '.join(str(x) for x in a); print(t); OUT.append(t)
show=lambda r,k=2:f"{r['est']:+.{k}f} [{r['lo']:+.{k}f}, {r['hi']:+.{k}f}]"; ci=lambda b:dict(lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5))); SX=('MALE','FEMALE')
P=pd.read_csv(R+'paper/babble_pool.csv'); J['babble pool']=dict(recordings=len(P),male=int((P.sex=='MALE').sum()),female=int((P.sex=='FEMALE').sum())); say('(a) recordings from which the babble is drawn:',J['babble pool'])
def draws(strata,unit,B=5000):                                           # resamples x items: how often each item is drawn, units within strata
    g=np.random.default_rng(0); M=np.zeros((B,len(unit)))
    for s in sorted(set(strata)):
        i=np.where(strata==s)[0]; us=sorted(set(unit[i])); m=g.multinomial(len(us),np.full(len(us),1/len(us)),size=B); pos={x:k for k,x in enumerate(us)}; M[:,i]=m[:,[pos[unit[k]] for k in i]]
    return M
L=pd.read_csv(R+'list_500.csv'); viv=(L.corpus=='vivos').values; U5=np.where(viv,L.spk.astype(str),['F%03d'%i for i in range(500)]); G5=L.g.values; D5=draws((L.corpus+L.g).values,U5)
V=pd.read_csv(R+'replication/rep_list.csv',keep_default_na=False); V=V[V.part=='R'].reset_index(drop=True); GV=V.g.values; DV=draws(GV,V.key.values)
J['speakers']={'main test':{s:dict(sentences=int((G5==s).sum()),VIVOS_speakers=len(set(U5[viv&(G5==s)])),VIVOS_sentences=int((viv&(G5==s)).sum()),FLEURS_sentences=int((~viv&(G5==s)).sum())) for s in SX},'ViMD':{s:int((GV==s).sum()) for s in SX}}; say('    test sentences by sex of the speaker:',J['speakers'])
def bysex(name,X,g,D,procs,base='noisy',quiet=False):                    # X: dict signal -> (numerator, denominator) per item; change against base for each sex and the difference women - men
    v={}
    for s in SX:
        k=(g==s); q=lambda t:(100*t[0][k].sum()/t[1][k].sum(),100*(D[:,k]@t[0][k])/(D[:,k]@t[1][k])); b=q(X[base]); J[f'{name}|{s}|{base}']=dict(value=b[0],**ci(b[1])); v[s]=b
        for p in procs: x=q(X[p]); v[s,p]=(x[0]-b[0],x[1]-b[1]); J[f'{name}|{s}|{p}']=dict(est=v[s,p][0],**ci(v[s,p][1]))
    d=lambda a,b:dict(est=b[0]-a[0],**ci(b[1]-a[1])); J[f'{name}|FEMALE - MALE|{base}']=d(v['MALE'],v['FEMALE'])
    for p in procs: J[f'{name}|FEMALE - MALE|{p}']=d(v['MALE',p],v['FEMALE',p])
    if not quiet: say(f'    {name}: {base} men {v["MALE"][0]:.2f}, women {v["FEMALE"][0]:.2f}')
    if not quiet: [say(f"        {p:9s} men {show(J[f'{name}|MALE|{p}'])} | women {show(J[f'{name}|FEMALE|{p}'])} | women - men {show(J[f'{name}|FEMALE - MALE|{p}'])}") for p in procs]
NZ=(('pooled',('babble','env')),('babble',('babble',)),('env',('env',))); PR=('gtcrn','dpdfnet2','hc','mix50'); NICE={'zipformer':'Zipformer','PhoWhisper fp16':'PhoWhisper','Whisper-large-v3':'Whisper-large-v3'}
def cells(x,num,den,col,n): return {p:(np.bincount(y.i,y[num],n),np.bincount(y.i,y[den],n).astype(float)) for p,y in x.groupby(col)}
say('\n(b) by sex of the speaker. WER on the main test, change against the noisy signal, points'); A=pd.read_csv(R+'paper/asr_clips.csv.gz'); A=A[A.noise!='none']
for a,nm in NICE.items():
    for z,zz in NZ: x=A[(A.asr==a)&A.noise.isin(zz)]; bysex(f'main|WER {nm}|{z}',cells(x,'err','n','proc',500),G5,D5,PR)
say('\n    accuracy of tone classifier C on the main test (boundaries from the clean recording), points'); m=pd.concat([pd.read_csv(R+'tone_v2/tone_v2_own_syllables.csv.gz'),pd.read_csv(R+'harmochrono/hc_tone_syllables.csv.gz')],ignore_index=True); m[['noise','snr','proc']]=m.cond.str.split('_',expand=True); m=m[m.noise!='none']; m['ok']=(m.C_clean==m.ref).astype(float); m['one']=1.
for z,zz in NZ: bysex(f'main|tone C|{z}',cells(m[m.noise.isin(zz)],'ok','one','proc',500),G5,D5,PR)
say('\n    ViMD with added noise: WER and tone accuracy'); POS={k:i for i,k in enumerate(V.key)}; cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',unicodedata.normalize('NFC',str(h).lower()))).strip()
ns={}; a_=sys.argv; sys.argv=['x',ROOT]; exec(open(ROOT+'/code/ana.py').read().split('rows=[]')[0],ns); sys.argv=a_; ali=ns['ali']          # the word alignment of every WER in the paper
REF=[cl(t) for t in V.text]
def errors(q): i,h=q; o,ins=ali(REF[i],cl(h)); return sum(x!=y for x,y in o)+ins,len(o)
for nm,f in(('Zipformer','rep_zip'),('PhoWhisper','rep_pho_fp16'),('Whisper-large-v3','rep_whisper_large_v3')):
    rows=[]
    for l in open(R+f'replication/{f}.jsonl',encoding='utf-8'):
        r=json.loads(l); k,c=r['k'].split('|')
        if k in POS and not c.startswith('none'): z,s,p=c.split('_'); rows.append((POS[k],z,p,r['hyp']))
    with ProcessPoolExecutor() as ex: e=list(ex.map(errors,[(q[0],q[3]) for q in rows],chunksize=100))
    x=pd.DataFrame([q[:3]+k for q,k in zip(rows,e)],columns=['i','noise','proc','err','n'])
    for z,zz in NZ: bysex(f'ViMD|WER {nm}|{z}',cells(x[x.noise.isin(zz)],'err','n','proc',len(V)),GV,DV,[p for p in PR if p in set(x.proc)])
t=pd.read_csv(R+'replication/rep_tone_syllables.csv.gz'); t=t[t.key.isin(POS)]; t[['noise','snr','proc']]=t.cond.str.split('_',expand=True); t=t[t.noise!='none']; t['i']=t.key.map(POS); t['ok']=(t.C==t.ref).astype(float); t['one']=1.
for z,zz in NZ: bysex(f'ViMD|tone C|{z}',cells(t[t.noise.isin(zz)],'ok','one','proc',len(V)),GV,DV,[p for p in PR if p in set(t.proc)])
say('\n    interventions with DPDFNet2 (main test), points of WER'); I={n:pd.read_csv(R+f'intervention/counts_{n}.csv.gz') for n in('region','source','cross')}
CON=(('onsets - middle of the rhyme','region','rEO','rEM'),('onsets - noisy','region','rEO','N'),('enhanced - noisy, own pitch','source','pEE','pNN'),('enhanced - noisy, both with the clean pitch','source','pEC','pNC'),('enhanced - noisy envelope, both with the clean source','cross','xE','xN'))
for a,nm in(('zip','Zipformer'),('pho','PhoWhisper')):
    for c,f,p,b in CON:
        x=I[f]; x=x[(x.asr==a)&x.arm.isin((p,b))&(x.noise!='none')].copy(); x['i']=x.key.astype(int)
        for z,zz in NZ: n_=f'interventions|{nm}|{c}|{z}'; bysex(n_,cells(x[x.noise.isin(zz)],'err','n','arm',500),G5,D5,(p,),b,True); q=[J.pop(f'{n_}|{s}|{p}') for s in SX+('FEMALE - MALE',)]; [J.pop(f'{n_}|{s}|{b}') for s in SX+('FEMALE - MALE',)]; J.update({f'{n_}|{s}':r for s,r in zip(SX+('FEMALE - MALE',),q)}); say(f"        {nm:10s} {c:54s} {z:7s} men {show(q[0])} | women {show(q[1])} | women - men {show(q[2])}")
say('\n(c) share of the rise in WER that remains when both signals carry the clean contour, in %'); B=rsm.weights(ROOT)
for a,nm in(('zip','Zipformer'),('pho','PhoWhisper')):
    for z,zz in NZ[:2]:                                                  # not for environmental noise alone: the rise there is so small that the resampled denominator reaches zero
        x=I['source']; x=x[(x.asr==a)&x.noise.isin(zz)&x.arm.isin(('pEC','pNC','pEE','pNN','E','N'))].copy(); x['i']=x.key.astype(int); T=cells(x,'err','n','arm',500); w=lambda p:(T[p][0].sum()/T[p][1].sum(),(B@T[p][0])/(B@T[p][1])); v={p:w(p) for p in T}
        for lab,(e,n) in(('resynthesised',('pEE','pNN')),('untouched',('E','N'))): f=lambda k:100*(v['pEC'][k]-v['pNC'][k])/(v[e][k]-v[n][k]); J[f'share|{nm}|{z}|of the rise between the {lab} clips']=r=dict(est=float(f(0)),**ci(f(1))); say(f"    {nm:10s} {z:7s} of the rise between the {lab} clips ({100*(v[e][0]-v[n][0]):.2f} points): {r['est']:.1f} [{r['lo']:.1f}, {r['hi']:.1f}]")
say('\n(d) tone classifier of the first plan, four noise conditions pooled, points against the noisy signal'); x=pd.DataFrame([json.loads(l) for l in open(R+'results_500.jsonl',encoding='utf-8')]); T=cells(x[x.noise!='none'],'tone_k','tone_n','proc',500); w=lambda p:(100*T[p][0].sum()/T[p][1].sum(),100*(B@T[p][0])/(B@T[p][1]))
for p in('gtcrn','dpdfnet2'): u,b=w(p),w('noisy'); J[f'registered tone classifier|{p} - noisy']=r=dict(est=float(u[0]-b[0]),**ci(u[1]-b[1])); say(f'    {p:9s} {show(r)}')
json.dump(J,open(R+'paper/eval_extra.json','w'),indent=0,ensure_ascii=False); open(R+'paper/eval_extra.txt','w',encoding='utf-8').write('\n'.join(OUT)+'\n')
