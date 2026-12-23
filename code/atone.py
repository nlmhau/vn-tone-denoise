import sys,glob,pickle,numpy as np,pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
W=sys.argv[1]; tr=[]
for f in glob.glob(W+'/tone_*.pkl'): tr+=pickle.load(open(f,'rb'))[0]
c=ExtraTreesClassifier(500,min_samples_leaf=2,max_features=.3,class_weight='balanced_subsample',n_jobs=4,random_state=0).fit(np.vstack([a[1] for a in tr]),np.concatenate([a[2] for a in tr])); c.n_jobs=1
R=[]
for f in glob.glob(W+'/atf_*.pkl'):
    F=pickle.load(open(f,'rb')); H=np.split(c.predict(np.vstack([a[4] for a in F])),np.cumsum([len(a[5]) for a in F])[:-1])
    R+=[dict(i=a[0],c=f'{a[1]}{a[2]}',proc=a[3],k=int((h==np.array(a[5])).sum()),n=len(a[5])) for a,h in zip(F,H)]
d=pd.DataFrame(R); g=d.groupby(['proc','c'])[['k','n']].sum(); T=(100*g.k/g.n).unstack().round(1); a=d.groupby('proc')[['k','n']].sum(); T.insert(0,'ALL',(100*a.k/a.n).round(1)); print('TONE ACCURACY'); print(T)
I=np.sort(d.i.unique()); B=np.random.default_rng(0).integers(len(I),size=(5000,len(I))); P={p:y.groupby('i')[['k','n']].sum().loc[I] for p,y in d.groupby('proc')}; q=lambda z:100*z.k.values[B].sum(1)/z.n.values[B].sum(1)
for p in P: e=q(P[p])-q(P['fixed_0.5']); print(p,'vs fixed_0.5',f'{e.mean():+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]')
