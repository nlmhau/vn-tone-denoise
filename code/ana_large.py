# H2/H3 for Whisper-large-v3 (robustness check). usage: ana_large.py <repo root> ; needs list_500.csv + whisper_large_v3_500.jsonl
import sys,re; ROOT=sys.argv[1]
src=open(sys.path[0]+'/ana.py').read().split('rows=[]')[0]; exec(src)
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
H={}
for l in open(ROOT+'/results/whisper_large_v3_500.jsonl',encoding='utf-8'): r=json.loads(l); H[r['k']]=r['hyp']
L=pd.read_csv(ROOT+'/results/list_500.csv'); C=[('none',99,'clean')]+[(a,b,p) for a in('env','babble') for b in(0,5) for p in('noisy','gtcrn','dpdfnet2','mix50')]
d=pd.DataFrame([dict(i=i,corpus=r.corpus,spk=r.spk,noise=a,snr=b,proc=p,ref=cl(r.txt)) for i,r in enumerate(L.itertuples()) for a,b,p in C]); print('clips',len(d),'transcripts',len(H))
E=[]
for r in d.itertuples(): o,ins=ali(r.ref,cl(H[f'{r.i}|{r.noise}_{r.snr}_{r.proc}'])); e=sum(a!=b for a,b in o)+ins; E.append((e,min(e,len(o)),len(o),ins>.5*len(o)))
d[['e','cap','n','loop']]=np.array(E,dtype=float); g=d.groupby(['noise','snr','proc'])[['e','cap','n','loop']].sum()
print('WER'); print((100*g.e/g.n).unstack().round(1).to_string()); print('WER capped at 100% per sentence'); print((100*g['cap']/g.n).unstack().round(1).to_string()); print('sentences with >50% insertions'); print(g.loop.unstack().to_string())
N=d[d.noise!='none']; I=np.sort(d.i.unique()); B=np.random.default_rng(0).integers(len(I),size=(5000,len(I)))
for t,x in [('pooled',N)]+[(f'{a} {b} dB',y) for (a,b),y in N.groupby(['noise','snr'])]+[(c,y) for c,y in N.groupby('corpus')]:
    for m in('e','cap'):
        P={p:y.groupby('i')[[m,'n']].sum().reindex(I).fillna(0).values for p,y in x.groupby('proc')}; q=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); s=[]
        for p in('gtcrn','dpdfnet2','mix50'): v=q(P[p])-q(P['noisy']); s.append(f'{p} {v.mean():+.1f} [{np.percentile(v,2.5):+.1f},{np.percentile(v,97.5):+.1f}]')
        print(t,'raw   ' if m=='e' else 'capped','vs noisy:',' | '.join(s))
