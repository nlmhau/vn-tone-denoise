import sys,glob,pickle,numpy as np,pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
W=sys.argv[1]; tr=[];te=[]
for f in glob.glob(W+'/tone_*.pkl'): a,b=pickle.load(open(f,'rb')); tr+=a;te+=b
for mode in('clean-only','multi-condition'):
    TR=[q for q in tr if mode!='clean-only' or q[3]=='clean']
    X=np.vstack([a[1] for a in TR]);y=np.concatenate([a[2] for a in TR])
    print('=====',mode); print('train syllables',len(y),dict(pd.Series(y).value_counts()))
    m=ExtraTreesClassifier(500,min_samples_leaf=2,max_features=.3,class_weight='balanced_subsample',n_jobs=4,random_state=0).fit(X,y)
    R=[]
    for i,nz,snr,p,F,l in te:
        for a,b in zip(l,m.predict(F)): R.append((i,nz,snr,p,a,b))
    d=pd.DataFrame(R,columns=['i','noise','snr','proc','ref','hyp']); d['ok']=d.ref==d.hyp
    print('test sentences',d.i.nunique(),'syllables',(d.proc=='clean').sum())
    print((100*d.groupby(['noise','snr','proc']).ok.mean()).round(1).unstack())
    I=np.sort(d.i.unique());B=np.random.default_rng(0).integers(len(I),size=(5000,len(I)))
    def bs(x,p,b):
        P={k:v.groupby('i').ok.agg(['sum','size']).reindex(I).fillna(0) for k,v in x.groupby('proc')}
        q=lambda z:100*z['sum'].values[B].sum(1)/z['size'].values[B].sum(1); e=q(P[p])-q(P[b]); return f'{e.mean():+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]'
    print('tone accuracy diff enhanced - baseline (pct points, 95% CI, sentence bootstrap)')
    for (nz,snr),x in d.groupby(['noise','snr']):
        for p in('gtcrn','dpdfnet2'): print(nz,snr,p,bs(x,p,'clean' if nz=='none' else 'noisy'))
    print('recall per tone, noise conditions pooled + clean'); e=d.assign(c=np.where(d.noise=='none',np.where(d.proc=='clean','clean','x'),d.noise+'_'+d.proc)); e=e[e.c!='x']
    print((100*e.pivot_table(index='ref',columns='c',values='ok')).round(0)); print(d[d.proc=='clean'].ref.value_counts().to_dict())
