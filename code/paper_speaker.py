# Robustness check: the same differences with VIVOS speakers (19) as the resampling unit instead of sentences. usage: paper_speaker.py <repo root>  -> results/paper/speaker_stats.json
import sys,json,numpy as np,pandas as pd; R=sys.argv[1]; L=pd.read_csv(R+'/results/list_500.csv'); L['i']=range(len(L)); V=L[L.corpus=='vivos']; sp={s:k for k,s in enumerate(sorted(V.spk.unique()))}; m=V.set_index('i').spk.map(sp); S=len(sp); B=np.random.default_rng(0).integers(S,size=(5000,S)); J={}
def diff(x,y): q=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); o=lambda t:100*t[0].sum()/t[1].sum(); e=q(x)-q(y); return dict(diff=float(o(x)-o(y)),lo=float(np.percentile(e,2.5)),hi=float(np.percentile(e,97.5)))
d=pd.read_csv(R+'/results/paper/asr_clips.csv.gz'); d=d[(d.noise!='none')&d.i.isin(m.index)]; d['s']=d.i.map(m)
for a,x in d.groupby('asr'):
    T={p:(np.bincount(g.s,g.err,S),np.bincount(g.s,g.n,S)) for p,g in x.groupby('proc')}
    for p in T:
        if p!='noisy': J[f'wer|{a}|{p}']=diff(T[p],T['noisy'])
t=pd.concat([pd.read_csv(R+'/results/tone_v2/tone_v2_own_syllables.csv.gz'),pd.read_csv(R+'/results/harmochrono/hc_tone_syllables.csv.gz')]); t=t[(t.cond.str[:4]!='none')&t.i.isin(m.index)]; t['proc']=t.cond.str.split('_').str[2]; t['s']=t.i.map(m)
for v in 'ABC':
    T={p:(np.bincount(g.s,(g[f'{v}_clean']==g.ref).astype(float),S),np.bincount(g.s,None,S).astype(float)) for p,g in t.groupby('proc')}
    for p in T:
        if p!='noisy': J[f'tone|{v}|{p}']=diff(T[p],T['noisy'])
json.dump(J,open(R+'/results/paper/speaker_stats.json','w'),indent=0)
for k,r in J.items(): print(f"{k:36s} {r['diff']:+.1f} [{r['lo']:+.1f},{r['hi']:+.1f}]")
