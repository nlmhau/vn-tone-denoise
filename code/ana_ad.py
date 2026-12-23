import sys
src=open(sys.path[0]+'/ana_whis.py').read().split("w=json.load(")[0].replace('range(73)','range(NS)').replace('integers(73,size=(5000,73))','integers(NS,size=(5000,NS))'); PAT,NS=sys.argv[2],int(sys.argv[3]); exec(src)
d=pd.DataFrame(rd(f'{W}/{PAT}_*.jsonl')); d[['num','den']]=[err(r,h) for r,h in zip(d.ref,d.hyp)]
g=d.groupby('proc')[['num','den']].sum(); w_=(100*g.num/g.den); c=d.groupby(['proc','noise','snr'])[['num','den']].sum(); c=(100*c.num/c.den).unstack([1,2]).round(1)
ref=sys.argv[4] if len(sys.argv)>4 else w_[[k for k in w_.index if k.startswith('fixed')]].idxmin()
P={p:y.groupby('i')[['num','den']].sum() for p,y in d.groupby('proc')}; print('sentences',d.i.nunique(),'baseline',ref)
c.columns=[f'{a[:3]}{b}' for a,b in c.columns]; c.insert(0,'WER',w_.round(2)); c['vs baseline [95% CI]']=[ci(P[p],P[ref]).replace('+-','-') for p in c.index]; print(c.sort_values('WER').to_string())
