# tone accuracy for the HarmoChrono clips next to the other processings (frozen v2 classifiers; predictions made on Kaggle by kaggle/hc500b.py)
# usage: hc_tone.py <repo root> <folder with the unpacked hc500_results.zip>
import sys,json,numpy as np,pandas as pd; ROOT,KG=sys.argv[1:3]
a=pd.read_csv(ROOT+'/results/tone_v2/tone_v2_own_syllables.csv.gz'); b=pd.read_csv(KG+'/hc_tone_syllables.csv.gz'); m=pd.concat([a,b[a.columns]],ignore_index=True); L=pd.read_csv(ROOT+'/results/list_500.csv')
k=m.cond.str.split('_',expand=True); m['noise']=k[0]; m['snr']=k[1].astype(int); m['proc']=k[2]; m['corpus']=L.corpus.values[m.i]; m['spk']=L.spk.values[m.i]
n=m.groupby('proc').size(); print('syllables per processing',n.to_dict()); assert n['hc']==n['noisy']==n['mix50hc'],'the HarmoChrono clips do not cover the same syllables'
x=m[m.proc.isin(['noisy','hc'])].pivot_table(index=['i','noise','snr','j'],columns='proc',values='ref'); assert (x.noisy==x.hc).all()
PR=['noisy','gtcrn','dpdfnet2','hc','mix50','mix50hc']; N=m[m.noise!='none']
def test(x,unit,t):
    U=np.sort(x[unit].unique()); B=np.random.default_rng(0).integers(len(U),size=(5000,len(U))); P={p:v.groupby(unit).ok.agg(['sum','size']).reindex(U).fillna(0).values for p,v in x.groupby('proc')}
    q=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); o=lambda z:100*z[:,0].sum()/z[:,1].sum(); r=[]
    for p,c in [(p,'noisy') for p in PR[1:]]+[('hc','dpdfnet2'),('mix50hc','mix50')]:
        e=q(P[p])-q(P[c]); r.append(f'{p}{"" if c=="noisy" else " minus "+c} {o(P[p])-o(P[c]):+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]')
    print(f'{t:26s} noisy {o(P["noisy"]):.1f} |',' | '.join(r))
for v,nm in zip('CAB',['C both (primary)','A prosodic','B spectral']):
    print('\n==========',nm)
    for suf,lab in(('_clean','boundaries from clean speech'),('_own','boundaries from the clip itself')):
        d=m.assign(ok=(m[v+suf]==m.ref).astype(int)); print('tone accuracy %,',lab); print((100*d.pivot_table(index=['noise','snr'],columns='proc',values='ok')).reindex(columns=['clean']+PR).round(1).to_string())
    for suf,lab in(('_clean','clean'),('_own','own')):
        d=N.assign(ok=(N[v+suf]==N.ref).astype(int)); test(d,'i',f'pooled, {lab} boundaries')
        for nz,x in d.groupby('noise'): test(x,'i',f'{lab}: {nz} only')
    d=N.assign(ok=(N[v+'_clean']==N.ref).astype(int))
    for (nz,sn),x in d.groupby(['noise','snr']): test(x,'i',f'clean: {nz} {sn} dB')
    test(d[d.corpus=='vivos'],'spk','clean: VIVOS, speaker-level')
