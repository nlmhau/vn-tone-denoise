import sys,re,glob,json,pickle
src=open(sys.path[0]+'/ana.py').read().split('rows=[]')[0]; exec(src)
from sklearn.ensemble import ExtraTreesClassifier
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',h.lower()))).strip()
def err(r,h): o,ins=ali(r,cl(h)); return sum(a!=b for a,b in o)+ins,len(o)
rd=lambda p:[json.loads(l) for f in glob.glob(p) for l in open(f)]
B=np.random.default_rng(0).integers(73,size=(5000,73))
def ci(A,C):  # frames with cols num,den indexed by i
    A,C=[z.reindex(range(73)).fillna(0) for z in(A,C)]; q=lambda z:100*z.num.values[B].sum(1)/z.den.values[B].sum(1); e=q(A)-q(C); return f'{e.mean():+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]'
m=pd.DataFrame([{**r,**dict(zip(('num','den'),err(r['ref'],r['hyp'])))} for r in rd(W+'/mix_*.jsonl')])
tr=[]
for f in glob.glob(W+'/tone_*.pkl'): tr+=pickle.load(open(f,'rb'))[0]
c=ExtraTreesClassifier(500,min_samples_leaf=2,max_features=.3,class_weight='balanced_subsample',n_jobs=4,random_state=0).fit(np.vstack([a[1] for a in tr]),np.concatenate([a[2] for a in tr]))
T_=[]
for f in glob.glob(W+'/mixf_*.pkl'):
    for i,nz,s,k,a,F,l in pickle.load(open(f,'rb')): T_.append(dict(i=i,noise=nz,snr=s,enh=k,a=a,num=int((c.predict(F)==np.array(l)).sum()),den=len(l)))
q=pd.DataFrame(T_)
def dup(z): b=z[z.a==0]; return pd.concat([z,b.assign(enh='dpdfnet2')])
m,q=dup(m),dup(q)
for n,z in(('MIX zipformer WER',m),('MIX tone accuracy',q)):
    g=z.groupby(['enh','noise','snr','a'])[['num','den']].sum(); print(n); print((100*g.num/g.den).round(1).unstack())
    for (k,nz,s),x in z.groupby(['enh','noise','snr']):
        P={a:y.set_index('i')[['num','den']] for a,y in x.groupby('a')}; print(' ',k,nz,s,'vs noisy:',{a:ci(P[a],P[0]) for a in(.25,.5,.75)})
