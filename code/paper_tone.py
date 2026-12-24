# Tone accuracy statistics for the paper from the stored syllable predictions of the frozen classifiers. usage: paper_tone.py <repo root>  -> results/paper/tone_stats.json
import sys,json,numpy as np,pandas as pd; R=sys.argv[1]
m=pd.concat([pd.read_csv(R+'/results/tone_v2/tone_v2_own_syllables.csv.gz'),pd.read_csv(R+'/results/harmochrono/hc_tone_syllables.csv.gz')],ignore_index=True); L=pd.read_csv(R+'/results/list_500.csv'); k=m.cond.str.split('_',expand=True); m['noise'],m['snr'],m['proc']=k[0],k[1].astype(int),k[2]; m['corpus']=L.corpus.values[m.i]
I=np.arange(500); B=np.random.default_rng(0).integers(500,size=(5000,500)); J={}; N=m[m.noise!='none']; pc=lambda v:(float(np.percentile(v,2.5)),float(np.percentile(v,97.5)))
def cells(x,col): return {p:(np.bincount(v.i,v[col],500),np.bincount(v.i,None,500).astype(float)) for p,v in x.groupby('proc')}
for v in 'ABC':
    for b in('clean','own'):
        m['ok']=(m[f'{v}_{b}']==m.ref).astype(float); N=m[m.noise!='none']; c=m[m.noise=='none']; J[f'{v}|{b}|pooled|clean']=dict(acc=100*c.ok.mean(),n=len(c))
        for sc,x in [('pooled',N)]+list(N.groupby('noise'))+[(f'{a} {s}',y) for (a,s),y in N.groupby(['noise','snr'])]+list(N.groupby('corpus')):
            T=cells(x,'ok'); q=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); o=lambda t:100*t[0].sum()/t[1].sum()
            for p,t in T.items():
                r=dict(acc=o(t),n=int(t[1].sum()))
                if p!='noisy': lo,hi=pc(q(t)-q(T['noisy'])); r.update(diff=o(t)-o(T['noisy']),lo=lo,hi=hi)
                J[f'{v}|{b}|{sc}|{p}']=r
c=m[m.noise=='none']; J['majority']=float(100*(c.ref==0).mean()); J['syllables']=int(len(c)); json.dump(J,open(R+'/results/paper/tone_stats.json','w'),indent=0)
for v in 'CAB': print(v,'clean',round(J[f'{v}|clean|pooled|clean']['acc'],1),{p:(round(J[f'{v}|clean|pooled|{p}']['acc'],1),[round(J[f'{v}|clean|pooled|{p}'].get(z,0),1) for z in('diff','lo','hi')]) for p in('noisy','gtcrn','dpdfnet2','hc','mix50','mix50hc')})
print('majority',J['majority'],'syllables',J['syllables'])
