# frame-level features for the v2 tone classifier. usage: tfeat.py W train|test shard nshards
import sys,os,pickle,glob,zlib,numpy as np,pandas as pd; import tcommon as c
W,mode,sh,ns=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); AL={}
for f in glob.glob(f'{W}/t2/al_{mode}.pkl.*'): AL.update(pickle.load(open(f,'rb')))
q=pd.read_csv(f'{W}/t2/{mode}.csv'); out={}
if mode=='train':
    N=c.Noise(W); E=c.Enh(W)
    for n,r in enumerate(q.itertuples()):
        if n%ns!=sh or r.key not in AL: continue
        S=c.syllables(AL[r.key])
        if not S: continue
        x=c.load(os.path.join(W,r.path)); x=x/(np.abs(x).max()+1e-9)*.5; d=dict(syl=S,g=r.g,spk=r.spk,corpus=r.corpus,split=r.split,score=AL[r.key]['score'],cond={'clean':c.frames(x,r.g)})
        if r.aug:   # one random noise condition, as in v1
            rng=np.random.default_rng(zlib.crc32(r.key.encode())); kind=str(rng.choice(['env','babble'])); snr=int(rng.choice([0,5])); nz=N(kind,len(x),rng); nz=nz*np.sqrt((x**2).mean()/(nz**2).mean())
            y=x+nz*10**(-snr/20); y=(y/max(1,np.abs(y).max())).astype('float32'); d['noise']=(kind,snr); d['cond']['noisy']=c.frames(y,r.g)
            for k in('gtcrn','dpdfnet2'): d['cond'][k]=c.frames(E(k,y),r.g)
        out[r.key]=d
else:
    for n,r in enumerate(q.itertuples()):
        if n%ns!=sh or r.key not in AL: continue
        i=int(r.key[2:]); A=np.load(f'{W}/big/{i}.npz'); out[i]=dict(syl=c.syllables(AL[r.key]),g=r.g,spk=r.spk,corpus=r.corpus,score=AL[r.key]['score'],cond={k:c.frames(A[k].astype('float32')/32767,r.g) for k in A.files})
pickle.dump(out,open(f'{W}/t2/f_{mode}.{sh}.pkl','wb')); print('done',mode,sh,len(out))
