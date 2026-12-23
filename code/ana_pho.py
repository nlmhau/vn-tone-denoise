import sys
src=open(sys.path[0]+'/ana_whis.py').read().split("w=json.load(")[0]; exec(src)
R=[]
for r in rd(W+'/pho_*.jsonl'):
    o,ins=ali(r['ref'],cl(r['hyp'])); e=sum(a!=b for a,b in o)+ins
    R.append(dict(i=r['i'],noise=r['noise'],snr=r['snr'],proc=r['proc'],num=e,den=len(o),cap=min(e,len(o)),loop=ins>.5*len(o)))
d=pd.DataFrame(R); print('PhoWhisper-small clips',len(d),'sentences',d.i.nunique(),'dups',d.duplicated(['i','noise','snr','proc']).sum())
g=d.groupby(['noise','snr','proc'])[['num','den','cap','loop']].sum()
for n,c in(('WER','num'),('WER capped','cap')): print(n); print((100*g[c]/g.den).round(1).unstack())
print('sentences with >50% insertions'); print(g.loop.unstack())
for (nz,s),x in d[d.noise!='none'].groupby(['noise','snr']):
    for c in('num','cap'):
        P={p:y.set_index('i')[[c,'den']].rename(columns={c:'num'}) for p,y in x.groupby('proc')}
        print(nz,s,'raw' if c=='num' else 'capped','vs noisy',{p:ci(P[p],P['noisy']) for p in('gtcrn','dpdfnet2','mix50','mix75')})
