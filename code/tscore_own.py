# protocol_tone_v2.md, Amendment 2: score the frozen classifiers with syllable boundaries taken from the clip being scored.
# usage: tscore_own.py W [hc]   ("hc" adds the HarmoChrono clips: t2/f_hc.*.pkl and kg/out_hc500/al_hc_*.json)
import sys,json,glob,pickle,numpy as np,pandas as pd,torch; import tdata,tcommon as c; from tnet import predict
W=sys.argv[1]; HC=len(sys.argv)>2; torch.set_num_threads(4); TAGS=dict(A='A_cw0_w128',B='B_cw0_w128',C='C_cw0_w128'); D=tdata.load(W,'test'); L={}; O={}
for f in glob.glob(W+'/t2/al_test.pkl.*'): L.update(pickle.load(open(f,'rb')))
for f in glob.glob(W+'/t2/own/al_own_*.json')+(glob.glob(W+'/kg/out_hc500/al_hc_*.json') if HC else []): O.update(json.load(open(f)))
if HC:
    for f in sorted(glob.glob(W+'/t2/f_hc.*.pkl')):
        for i,cd in pickle.load(open(f,'rb')).items(): D[i]['cond'].update(cd)
print('sentences',len(D),'clips',sum(len(d['cond']) for d in D.values()),'own alignments',len(O))
D2={}; fail=set(); SH=[]
for i,d in D.items():
    S0=d['syl']; ws=L[f'T_{i}']['words']
    for cond,fr in d['cond'].items():
        a=O.get(f'{i}|{cond}'); S=c.syllables(dict(words=ws,al=a['al'])) if a else None
        if S is None or len(S)!=len(S0) or any(x[2]!=y[2] for x,y in zip(S,S0)): fail.add((i,cond)); S=S0   # these clips are scored as wrong below
        else: SH+=[(cond.split('_')[2],abs((x[0]+x[1])/2-(y[0]+y[1])/2),abs((x[1]-x[0])-(y[1]-y[0]))) for x,y in zip(S,S0)]
        D2[(i,cond)]=dict(syl=S,cond={cond:fr})
print('clips whose own alignment is missing or unusable (scored as wrong):',len(fail),sorted(fail)[:10])
def table(Z,key,suf):
    m=pd.DataFrame([(key(k),cd,j) for k,cd,j in Z['meta']],columns=['i','cond','j']); m['ref']=Z['y']
    for v,t in TAGS.items(): m[v+suf]=predict(f'{W}/t2/models/model_{t}.pt',Z)
    return m
Z=tdata.windows(D); mc=table(Z,lambda k:k,'_clean'); del Z; Z=tdata.windows(D2); mo=table(Z,lambda k:k[0],'_own'); del Z
m=mc.merge(mo,on=['i','cond','j','ref'],validate='one_to_one'); assert len(m)==len(mc)==len(mo)
bad=pd.Series(list(zip(m.i,m.cond))).isin(fail).values
for v in TAGS: m.loc[bad,v+'_own']=-1
k=m.cond.str.split('_',expand=True); m['noise']=k[0]; m['snr']=k[1].astype(int); m['proc']=k[2]; m['corpus']=[D[i]['corpus'] for i in m.i]; m['spk']=[D[i]['spk'] for i in m.i]
try:   # the clean-boundary predictions must reproduce the frozen scoring run
    old=pd.read_csv(W+'/t2/tone_v2_500_syllables.csv.gz').rename(columns={'key':'cond'}); x=m.merge(old,on=['i','cond','j']); print('check against the frozen scoring run: syllables',len(x),'| identical predictions',{v:bool((x[v+'_clean']==x[n]).all()) for v,n in zip('ABC',['A prosodic','B spectral','C both'])})
except Exception as e: print('check against frozen run skipped',repr(e)[:200])
s=pd.DataFrame(SH,columns=['proc','centre','dur']); print('\nhow far own boundaries are from the clean-speech boundaries (ms): median and 90th percentile of |centre shift|, median |duration change|')
print((1000*s.groupby('proc').agg(centre_median=('centre','median'),centre_p90=('centre',lambda a:a.quantile(.9)),dur_median=('dur','median'))).round(0).to_string())
PR=[p for p in('noisy','gtcrn','dpdfnet2','mix50','hc','mix50hc') if p in set(m.proc)]; N=m[m.noise!='none']; out=[]
def test(x,unit,t,col):
    U=np.sort(x[unit].unique()); B=np.random.default_rng(0).integers(len(U),size=(5000,len(U))); P={p:v.groupby(unit)[col].agg(['sum','size']).reindex(U).fillna(0).values for p,v in x.groupby('proc')}
    q=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); o=lambda z:100*z[:,0].sum()/z[:,1].sum(); r=[]
    for p,b in [(p,'noisy') for p in PR[1:]]+([('hc','dpdfnet2')] if 'hc' in PR else []):
        e=q(P[p])-q(P[b]); r.append(f'{p}{"" if b=="noisy" else " minus "+b} {o(P[p])-o(P[b]):+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]')
    print(f'{t:30s} noisy {o(P["noisy"]):.1f} |',' | '.join(r))
for v,nm in zip('CAB',['C both (primary)','A prosodic','B spectral']):
    print('\n==========',nm)
    for suf,lab in(('_own','boundaries from the clip itself'),('_clean','boundaries from clean speech (as in the main scoring)')):
        d=m.assign(ok=(m[v+suf]==m.ref).astype(int)); print('tone accuracy %,',lab); print((100*d.pivot_table(index=['noise','snr'],columns='proc',values='ok')).reindex(columns=['clean']+PR).round(1).to_string())
    for suf,lab in(('_own','own'),('_clean','clean')):
        d=N.assign(ok=(N[v+suf]==N.ref).astype(int)); test(d,'i',f'pooled, {lab} boundaries','ok')
    d=N.assign(ok=(N[v+'_own']==N.ref).astype(int))
    for (nz,sn),x in d.groupby(['noise','snr']): test(x,'i',f'own: {nz} {sn} dB','ok')
    for cp,x in d.groupby('corpus'): test(x,'i',f'own: corpus {cp}','ok')
    test(d[d.corpus=='vivos'],'spk','own: VIVOS, speaker-level','ok')
for v in TAGS:
    for suf in('_own','_clean'): m[v+suf+'_ok']=(m[v+suf]==m.ref).astype(int)
tag='_hc' if HC else ''; m[['i','cond','j','ref']+[v+s for v in TAGS for s in('_clean','_own')]].to_csv(f'{W}/t2/tone_v2_own{tag}_syllables.csv.gz',index=False)
g=m.groupby(['i','corpus','spk','noise','snr','proc'])[[v+s+'_ok' for v in TAGS for s in('_clean','_own')]].sum().join(m.groupby(['i','corpus','spk','noise','snr','proc']).size().rename('tone_n')).reset_index(); g.to_json(f'{W}/t2/tone_v2_own{tag}.jsonl',orient='records',lines=True,force_ascii=False); print('\nsaved',len(g),'clips')
