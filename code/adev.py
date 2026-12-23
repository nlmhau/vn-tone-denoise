import sys; sys.path.insert(0,sys.path[0]); ARG=(int(sys.argv[2]),int(sys.argv[3])); W0=sys.argv[1]; N0=sys.argv[4]
sys.argv=['x',W0,'99','100',N0]
h=open(sys.path[0]+'/run.py').read().split("out=open(")[0].replace("t[t.rs>=32]","t[(t.rs<32)&(t.rs>=24)]").replace("('gtcrn','dpdfnet2')}","('dpdfnet2',)}")
assert '(t.rs<32)' in h and "('dpdfnet2',)" in h; exec(h); shard,nsh=ARG
import os; from adapt import Mixer,CFG
os.makedirs(W+'/wavdev',exist_ok=True); o=open(f'{W}/adev_{shard}.jsonl','w'); T=time.time()
if shard==0: print('dev sentences',len(t),flush=True)
for i,r in t.iterrows():
    if i%nsh!=shard: continue
    x=load(f'{W}/fleurs/vi_vn/audio/test/{r.f}'); x=x/np.abs(x).max()*.5
    for kind in('env','babble'):
        rng=np.random.default_rng(zlib.crc32(f'{r.f}{kind}'.encode())); n,cat=noise(kind,len(x),rng); n=n*np.sqrt((x**2).mean()/(n**2).mean())
        for snr in(0,5):
            y=x+n*10**(-snr/20); y=(y/max(1,np.abs(y).max())).astype('float32'); e=enh('dpdfnet2',y)[0]; m=Mixer(y,e,r.g=='MALE')
            for c,v in {'noisy':None,**CFG}.items(): o.write(json.dumps(dict(i=int(i),noise=kind,snr=snr,proc=c,ref=r.txt,hyp=asr(y if v is None else m(v))),ensure_ascii=False)+'\n')
    o.flush()
print('done',shard,round(time.time()-T))
