import sys,re,glob,json,pickle
src=open(sys.path[0]+'/ana.py').read().split('rows=[]')[0]; exec(src)
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',h.lower()))).strip()
def err(r,h): o,ins=ali(r,cl(h)); return sum(a!=b for a,b in o)+ins,len(o)
rd=lambda p:[json.loads(l) for f in glob.glob(p) for l in open(f)]
B=np.random.default_rng(0).integers(73,size=(5000,73))
def ci(A,C):  # frames with cols num,den indexed by i
    A,C=[z.reindex(range(73)).fillna(0) for z in(A,C)]; q=lambda z:100*z.num.values[B].sum(1)/z.den.values[B].sum(1); e=q(A)-q(C); return f'{e.mean():+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]'
w=json.load(open(W+'/whisfinal_keep.json'))+rd(W+'/whisredo_*.jsonl'); d=pd.DataFrame([{**r,**dict(zip(('num','den'),err(r['ref'],r['hyp'])))} for r in w]); print('WHISPER-small sentences',d.i.nunique())
g=d.groupby(['noise','snr','proc'])[['num','den']].sum(); print((100*g.num/g.den).round(1).unstack())
for (nz,s),x in d[d.noise!='none'].groupby(['noise','snr']):
    P={p:y.set_index('i')[['num','den']] for p,y in x.groupby('proc')}; print(nz,s,{p:ci(P[p],P['noisy']) for p in('gtcrn','dpdfnet2')})
