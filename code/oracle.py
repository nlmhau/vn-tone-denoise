import sys
src=open(sys.path[0]+'/ana_whis.py').read().split("w=json.load(")[0]; exec(src)
z=pd.DataFrame(rd(W+'/conf_*.jsonl')); z[['e','n']]=[err(r,h) for r,h in zip(z.ref,z.hyp)]
print('rows',len(z),'log-probs available',z.lp.notna().mean())
A5=[0,.25,.5,.75,1]; A4=[0,.5,.75,1]
p=pd.DataFrame(rd(W+'/pho_*.jsonl')); p=p[p.proc.isin(['noisy','mix50','mix75','dpdfnet2'])&(p.noise!='none')].copy(); p['a']=p.proc.map({'noisy':0,'mix50':.5,'mix75':.75,'dpdfnet2':1}); p[['e','n']]=[err(r,h) for r,h in zip(p.ref,p.hyp)]
K=['i','noise','snr']; piv=lambda d,v,A:d.pivot_table(index=K,columns='a',values=v)[A]
EZ,EP=piv(z,'e',A5),piv(p,'e',A4); N=z.groupby(K).n.first(); LP=piv(z,'lp',A5) if z.lp.notna().any() else None
assert (EZ.index==EP.index).all(); idx=EZ.index; sent=idx.get_level_values(0).values
FT=np.array([z[z.a==0].set_index(K).loc[k,'ft'] for k in idx]); 
def tie(E,A): # oracle; ties -> closest to 0.5 (index)
    M=E[A].values-0; pen=np.abs(np.array(A)-.5)*1e-3; return (M+pen).argmin(1)
def boot(e1,e0):
    s=pd.DataFrame(dict(i=sent,a=e1,b=e0,n=N.loc[idx].values)).groupby('i').sum().values; q=s[B].sum(1); d=100*(q[:,0]-q[:,1])/q[:,2]; return f'{d.mean():+.2f} [{np.percentile(d,2.5):+.2f},{np.percentile(d,97.5):+.2f}]'
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.model_selection import GroupKFold
def learned(E,A,X):
    Y=E[A].values/N.loc[idx].values[:,None]; o=np.zeros(len(E),int); f=np.full(len(E),0)
    for tr,te in GroupKFold(10,shuffle=True,random_state=0).split(X,groups=sent):
        m=ExtraTreesRegressor(400,min_samples_leaf=8,random_state=0,n_jobs=4).fit(X[tr],Y[tr]-Y[tr].mean(1,keepdims=True)); o[te]=m.predict(X[te]).argmin(1); f[te]=E[A].values[tr].sum(0).argmin()
    return o,f
def report(name,E,A,other):
    M=E[A].values; r=np.arange(len(M)); base=M[:,A.index(.5)]; S={f'fixed {a}':np.full(len(M),j) for j,a in enumerate(A)}
    c=pd.DataFrame(M,index=idx,columns=range(len(A))).groupby(level=[1,2]).transform('sum').values.argmin(1); S['best per noise x SNR (oracle condition)']=c
    S['ORACLE per sentence']=tie(E,A); S['chosen by OTHER ASR oracle']=np.array([A.index(A4[j]) for j in tie(other,A4)])
    if LP is not None: S['zipformer confidence']=LP[A].values.argmax(1)
    X=np.c_[FT,LP[A].values,LP[A].values-LP[[.5]].values] if LP is not None else FT
    S['learned (10-fold CV)'],S['fixed, ratio picked by CV']=learned(E,A,X)
    print('\n==',name); tot=N.loc[idx].sum()
    for k,j in S.items():
        v=M[r,j]; by=pd.Series(v,idx).groupby(level=[1,2]).sum()/N.groupby(level=[1,2]).sum()*100
        print(f'{k:42s} WER {100*v.sum()/tot:5.1f} | {" ".join(f"{a[0]}{a[1]}:{x:.1f}" for a,x in by.items())} | vs 0.5: {boot(v,base)}')
    print('sentences where 0.5 already ties the oracle: %.0f%%'%(100*(base==M.min(1)).mean()))
report('zipformer',EZ,A5,EP); report('PhoWhisper',EP,A4,EZ)
