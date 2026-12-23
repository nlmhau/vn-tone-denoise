import sys
src=open(sys.path[0]+'/ana_whis.py').read().split("d=pd.DataFrame(")[0]; exec(src)
R=[]
for r in w:
    o,ins=ali(r['ref'],cl(r['hyp'])); R.append(dict(i=r['i'],noise=r['noise'],snr=r['snr'],proc=r['proc'],n=len(o),ins=ins,dele=sum(b is None for a,b in o),sub=sum(b is not None and a!=b for a,b in o),loop=ins>len(o)*.5))
d=pd.DataFrame(R); print(len(d),d.duplicated(['i','noise','snr','proc']).sum()); g=d.groupby(['noise','snr','proc']).sum(); print((100*g[['ins','dele','sub']].div(g.n,axis=0)).round(1).assign(loops=g.loop))
c=d.assign(e=(d.ins+d.dele+d['sub']).clip(upper=d.n)).groupby(['noise','snr','proc'])[['e','n']].sum(); print('WER capped at 100% per sentence'); print((100*c.e/c.n).round(1).unstack())
