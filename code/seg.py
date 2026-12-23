import sys,re
src=open(sys.path[0]+'/ana.py').read().split('rows=[]')[0]; exec(src)
ON=re.compile(r'^(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdđghklmnpqrstvx])?(.*)$')
def parts(b):
    o,r=ON.match(b).groups(); k=re.search(r'(ng|nh|ch|[cmnpt])$',r); k=k.group(1) if k else ''
    return {'k':'c','q':'c','qu':'c','gh':'g','ngh':'ng'}.get(o or '',o or ''),r[:len(r)-len(k)] if k else r,k
R=[]
for f in glob.glob(W+'/res_*.jsonl'):
    for l in open(f):
        r=json.loads(l); o,ins=ali(r['ref'],r['hyp']); q=dict(i=r['i'],noise=r['noise'],snr=r['snr'],proc=r['proc'],n=len(o),ins=ins,dele=0,sub=0,onset=0,vowel=0,coda=0,tone=0)
        for a,b in o:
            if b is None: q['dele']+=1
            elif a!=b:
                q['sub']+=1; x,y=parts(a[0]),parts(b[0])
                for k,u_,v_ in zip(('onset','vowel','coda'),x,y): q[k]+=u_!=v_
                q['tone']+=a[1]!=b[1]
        R.append(q)
d=pd.DataFrame(R); g=d.groupby(['noise','snr','proc']).sum().drop(columns='i'); K=['ins','dele','sub','onset','vowel','coda','tone']
print((100*g[K].div(g.n,axis=0)).round(2)); I=np.sort(d.i.unique()); B=np.random.default_rng(0).integers(len(I),size=(5000,len(I)))
for (nz,s),x in d[d.noise!='none'].groupby(['noise','snr']):
    P={p:y.set_index('i').loc[I] for p,y in x.groupby('proc')}
    for p in('gtcrn','dpdfnet2'):
        out=[]
        for k in('dele','sub'):
            e=100*(P[p][k].values-P['noisy'][k].values)[B].sum(1)/P[p].n.values[B].sum(1); out.append(f'{k} {e.mean():+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]')
        print(nz,s,p,*out)
