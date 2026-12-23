# mode feats: python tone.py W shard nsh ; acoustic-only tone features on syllables time-aligned on CLEAN audio
import sys; W=sys.argv[1]; ARG=(int(sys.argv[2]),int(sys.argv[3]))
sys.argv=['x',W,'99','100','140']
exec(open(sys.path[0]+'/run.py').read().split("out=open(")[0])
src=open(sys.path[0]+'/ana.py').read().split('rows=[]')[0].replace('W=sys.argv[1]; T=','T='); exec(src)
import pickle
shard,nsh=ARG if 'ARG' in globals() else (shard,nsh)
def syl(x,ref):
    st=R.create_stream(); st.accept_waveform(SR,x); R.decode_stream(st); r=st.result; ws=[]
    for tk,ts in zip(r.tokens,r.timestamps):
        if tk.startswith(('▁',' ')) or not ws: ws.append([tk.strip('▁ '),ts])
        else: ws[-1][0]+=tk
    ws=[w for w in ws if w[0]]
    o,_=ali(ref,' '.join(w[0] for w in ws)); o=o[::-1]
    H=[sp(w[0].lower()) for w in ws]; res=[];j=0
    for a,b in o:
        if b is None: continue
        while j<len(H) and H[j]!=b: j+=1
        if j>=len(H): break
        if a==b:
            t0=ws[j][1]; t1=ws[j+1][1] if j+1<len(ws) else len(x)/SR
            res.append((max(0,t0-.04),min(t1+.02,t0+.45),a[1]))
        j+=1
    return res
def feats(y,S,lo,hi):
    p=parselmouth.Sound(y.astype('float64'),SR).to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi)
    f=p.selected_array['frequency'];q=p.selected_array['strength'];T0=p.xs(); v=f>0
    med=np.median(f[v]) if v.any() else 150.
    s=np.where(v,12*np.log2(np.maximum(f,1)/med),np.nan); fi=np.interp(T0,T0[v],s[v]) if v.any() else np.zeros(len(f))
    e=np.array([10*np.log10((y[max(0,int((c-.0125)*SR)):int((c+.0125)*SR)]**2).mean()+1e-8) for c in T0]); e-=e.max()
    X=[]
    for a,b,_ in S:
        g=np.linspace(a,b,12); X.append(np.r_[np.interp(g,T0,fi),np.interp(g,T0,v.astype(float)),np.interp(g,T0,q),np.interp(g,T0,e),b-a,np.interp([a-.1,a-.05,b+.05,b+.1],T0,fi)])
    return np.array(X)
sel=set(t.id); out=[]
A=[pd.read_csv(f'{W}/fleurs/vi_vn/{s}.tsv',sep='\t',header=None,quoting=3,usecols=[0,1,3,6],names=['id','f','raw','txt','ch','n','g']).assign(s=s) for s in('dev','test')]
A=pd.concat(A); A=A[~A.id.isin(sel)&~A.txt.isin(set(t.txt))&~A.txt.str.contains(r'[0-9]')].reset_index(drop=True)
tr=[]
for i,r in A.iterrows():
    if i%nsh!=shard: continue
    x=load(f'{W}/fleurs/vi_vn/audio/{r.s}/{r.f}'); x=x/(np.abs(x).max()+1e-9)*.5; S=syl(x,r.txt)
    if not S: continue
    P=(65,350) if r.g=='MALE' else (100,500); lab=[z[2] for z in S]; tr.append((r.id,feats(x,S,*P),lab,'clean'))
    if (i//nsh)%3==0:
        rng=np.random.default_rng(10**6+i); n,cat=noise(rng.choice(['env','babble']),len(x),rng); n=n*np.sqrt((x**2).mean()/(n**2).mean())
        y=x+n*10**(-rng.choice([0,5])/20); y=(y/max(1,np.abs(y).max())).astype('float32'); tr.append((r.id,feats(y,S,*P),lab,'noisy'))
        for k in D: tr.append((r.id,feats(enh(k,y)[0],S,*P),lab,k))
te=[]
for i,r in t.iterrows():
    if i%nsh!=shard: continue
    x=load(f'{W}/fleurs/vi_vn/audio/test/{r.f}'); x=x/np.abs(x).max()*.5; P=(65,350) if r.g=='MALE' else (100,500)
    S=syl(x,r.txt); lab=[z[2] for z in S]
    def add(kind,snr,proc,y): te.append((i,kind,snr,proc,feats(y,S,*P),lab))
    add('none',99,'clean',x)
    for k in D: add('none',99,k,enh(k,x)[0])
    for kind in('env','babble'):
        rng=np.random.default_rng(zlib.crc32(f'{r.f}{kind}'.encode())); n,cat=noise(kind,len(x),rng); n=n*np.sqrt((x**2).mean()/(n**2).mean())
        for snr in(0,5):
            y=x+n*10**(-snr/20); y=(y/max(1,np.abs(y).max())).astype('float32'); add(kind,snr,'noisy',y)
            for k in D: add(kind,snr,k,enh(k,y)[0])
pickle.dump((tr,te),open(f'{W}/tone_{shard}.pkl','wb')); print(shard,len(tr),len(te))
