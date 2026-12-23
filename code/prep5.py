import sys,os,pickle; W,sh,ns,LIM=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); sys.argv=['x',W,str(sh),str(ns)]
exec(open(sys.path[0]+'/tone.py').read().split('sel=set(t.id)')[0]); shard,nsh=sh,ns
def snr_(p):
    x=load(p); e=10*np.log10((x[:len(x)//320*320].reshape(-1,320)**2).mean(1)+1e-12); return np.percentile(e,95)-np.percentile(e,8)
if not os.path.exists(W+'/big/list.csv'):
    assert shard==0; V=W+'/vivos/vivos/test'
    g=dict(l.split()[:2] for l in open(V+'/genders.txt') if l.strip()); v=pd.DataFrame([l.rstrip('\n').split(' ',1) for l in open(V+'/prompts.txt') if l.strip()],columns=['f','txt'])
    v['spk']=v.f.str.rsplit('_',n=1).str[0]; v['g']=v.spk.map(lambda s:'MALE' if g[s].lower().startswith('m') else 'FEMALE'); v['txt']=v.txt.str.lower(); v['path']=[f'{V}/waves/{s}/{f}.wav' for s,f in zip(v.spk,v.f)]
    v=v[~v.txt.str.contains('[0-9]')&(v.txt.str.split().str.len()>=5)].sample(frac=1,random_state=1).drop_duplicates('txt'); v['k']=v.groupby('spk').cumcount(); v=v.sort_values('k',kind='stable').head(350).assign(corpus='vivos')
    f=pd.read_csv(f'{W}/fleurs/vi_vn/train.tsv',sep='\t',header=None,quoting=3,usecols=[0,1,3,6],names=['id','f','raw','txt','ch','n','g']); used=set(t.txt)
    f=f[~f.txt.str.contains(r'[0-9fjwz%$]')&~f.txt.isin(used)].sample(frac=1,random_state=1); f['path']=f'{W}/fleurs/vi_vn/audio/train/'+f.f; f=f[[os.path.exists(p) for p in f.path]]
    keep=[];ids=set()
    for r in f.itertuples():
        if r.id in ids: continue
        if snr_(r.path)>=32: keep.append(r.Index); ids.add(r.id)
        if len(keep)==150: break
    f=f.loc[keep].assign(corpus='fleurs',spk='?'); q=pd.concat([v,f])[['corpus','spk','g','f','txt','path']].sample(frac=1,random_state=2).reset_index(drop=True); q.to_csv(W+'/big/list.csv',index=False); print(q.groupby(['corpus','g']).size().to_dict(),'speakers',v.spk.nunique(),flush=True)
q=pd.read_csv(W+'/big/list.csv'); T00=time.time(); c=0
for i,r in q.head(LIM).iterrows():
    if i%nsh!=shard or os.path.exists(f'{W}/big/{i}.pkl'): continue
    x=load(os.path.join(W,r.path)); x=x/np.abs(x).max()*.5; P=(65,350) if r.g=='MALE' else (100,500); S=syl(x,r.txt); lab=[z[2] for z in S]; R_=[];A={}
    def add(nz,sn,p,y): 
        A[f'{nz}_{sn}_{p}']=(np.clip(y,-1,1)*32767).astype('int16'); d=dict(i=int(i),corpus=r.corpus,spk=r.spk,noise=nz,snr=sn,proc=p,ref=r.txt,hyp=asr(y))
        if p!='clean':
            d['stoi']=float(stoi(x,y,SR))
            try: d['pesq']=float(pesq(SR,x,y,'wb'))
            except Exception: d['pesq']=None
        R_.append((d,feats(y,S,*P) if S else None,lab))
    add('none',99,'clean',x)
    for kind in('env','babble'):
        rng=np.random.default_rng(zlib.crc32(f'{r.f}{kind}'.encode())); n,cat=noise(kind,len(x),rng); n=n*np.sqrt((x**2).mean()/(n**2).mean())
        for sn in(0,5):
            y=x+n*10**(-sn/20); y=(y/max(1,np.abs(y).max())).astype('float32'); add(kind,sn,'noisy',y); e=None
            for k in('gtcrn','dpdfnet2'): e=enh(k,y)[0]; add(kind,sn,k,e)
            add(kind,sn,'mix50',(.5*e+.5*y).astype('float32'))
    np.savez(f'{W}/big/{i}.npz',**A); pickle.dump(R_,open(f'{W}/big/{i}.tmp','wb')); os.rename(f'{W}/big/{i}.tmp',f'{W}/big/{i}.pkl'); c+=1
print('done',shard,c,'s/sentence',round((time.time()-T00)/max(c,1),1))
