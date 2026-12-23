import sys,glob,json,unicodedata as u,numpy as np,pandas as pd
W=sys.argv[1]; T={'\u0300':'huyền','\u0301':'sắc','\u0309':'hỏi','\u0303':'ngã','\u0323':'nặng'}
def sp(w):
    d=u.normalize('NFD',w); t=[T[c] for c in d if c in T]; return u.normalize('NFC',''.join(c for c in d if c not in T)).replace('qui','quy'),(t or ['ngang'])[0]
def ali(r,h):
    R=[sp(w) for w in r.split()];H=[sp(w) for w in h.lower().split()];n,m=len(R),len(H)
    c=np.zeros((n+1,m+1));c[:,0]=range(n+1);c[0]=range(m+1)
    s=lambda a,b:0 if a==b else .5 if a[0]==b[0] else 1.1
    for i in range(n):
        for j in range(m): c[i+1,j+1]=min(c[i,j]+s(R[i],H[j]),c[i,j+1]+1,c[i+1,j]+1)
    i,j=n,m;o=[]; ins=0
    while i or j:
        if i and j and abs(c[i,j]-c[i-1,j-1]-s(R[i-1],H[j-1]))<1e-9: o.append((R[i-1],H[j-1]));i-=1;j-=1
        elif i and abs(c[i,j]-c[i-1,j]-1)<1e-9: o.append((R[i-1],None));i-=1
        else: ins+=1;j-=1
    return o,ins
rows=[];conf=[]
for f in glob.glob(W+'/res_*.jsonl'):
    for l in open(f):
        try: r=json.loads(l)
        except Exception: continue
        o,ins=ali(r['ref'],r['hyp']); ok=sum(a==b for a,b in o); to=sum(b is not None and a!=b and a[0]==b[0] for a,b in o)
        r.update(n=len(o),ok=ok,tone=to,err=len(o)-ok+ins); rows.append(r)
        conf+=[(r['noise'],r['snr'],r['proc'],a[1],b[1]) for a,b in o if b is not None and a[0]==b[0]]
d=pd.DataFrame(rows); 
full=d.groupby('i').size(); d=d[d.i.isin(full[full==full.max()].index)]
print('sentences',d.i.nunique(),'syllables',d[d.proc=='clean'].n.sum())
g=d.groupby(['noise','snr','proc']); S=g[['n','ok','tone','err','nv','miss','gross','nvv','fine']].sum()
tab=pd.DataFrame({'WER%':100*S.err/S.n,'tone/all%':100*S.tone/S.n,'tone|base ok%':100*S.tone/(S.ok+S.tone),'n_tone':S.tone,'F0 gross%':100*S.gross/S.nvv,'F0 miss%':100*S.miss/S.nv,'F0 fine st':np.sqrt(S.fine/(S.nvv-S.gross)),'PESQ':g.pesq.mean(),'STOI':g.stoi.mean()}); print(tab.round(2).to_string()); tab.to_csv(W+'/pilot_table.csv')
rng=np.random.default_rng(0); I=np.sort(d.i.unique()); B=rng.integers(len(I),size=(5000,len(I)))
M={'WER':('err',['n']),'tone|base':('tone',['ok','tone']),'F0gross':('gross',['nvv']),'F0miss':('miss',['nv'])}
print('paired bootstrap: enhanced - baseline, pct points [95% CI]')
for (nz,snr),x in d.groupby(['noise','snr']):
    base='clean' if nz=='none' else 'noisy'
    if nz=='none': x=d[d.noise=='none']
    P={p:y.set_index('i').loc[I] for p,y in x.groupby('proc')}
    for p in('gtcrn','dpdfnet2'):
        if p not in P: continue
        s=f'{nz:7s}{snr:3d} {p:9s}'
        for k,(a,b) in M.items():
            q=lambda z:100*z[a].values[B].sum(1)/z[b].sum(axis=1).values[B].sum(1)
            e=q(P[p])-q(P[base]); s+=f' {k} {e.mean():+.2f} [{np.percentile(e,2.5):+.2f},{np.percentile(e,97.5):+.2f}]'
        print(s)
c=pd.DataFrame(conf,columns=['noise','snr','proc','ref','hyp']); c=c[c.noise!='none']; c['bad']=c.ref!=c.hyp
print((100*c.pivot_table(index='ref',columns='proc',values='bad')).round(2)); print(c.groupby(['ref','proc']).size().unstack())
print(c[c.bad].groupby(['proc','ref','hyp']).size().groupby('proc',group_keys=False).nlargest(5))
