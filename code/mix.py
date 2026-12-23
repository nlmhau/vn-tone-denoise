# noisy/enhanced mixing: y = a*enh + (1-a)*noisy ; saves audio for the second ASR
import sys,pickle; W=sys.argv[1]
hdr=open(sys.path[0]+'/tone.py').read().split('sel=set(t.id)')[0]; exec(hdr)
out=open(f'{W}/mix_{shard}.jsonl','w'); F=[]
for i,r in t.iterrows():
    if i%nsh!=shard: continue
    x=load(f'{W}/fleurs/vi_vn/audio/test/{r.f}'); x=x/np.abs(x).max()*.5; P=(65,350) if r.g=='MALE' else (100,500)
    S=syl(x,r.txt); lab=[z[2] for z in S]; sv={'none_99_clean':x}
    for kind in('env','babble'):
        rng=np.random.default_rng(zlib.crc32(f'{r.f}{kind}'.encode())); n,cat=noise(kind,len(x),rng); n=n*np.sqrt((x**2).mean()/(n**2).mean())
        for snr in(0,5):
            y=x+n*10**(-snr/20); y=(y/max(1,np.abs(y).max())).astype('float32'); sv[f'{kind}_{snr}_noisy']=y
            for k in D:
                z=enh(k,y)[0]; sv[f'{kind}_{snr}_{k}']=z
                for a in(0,.25,.5,.75,1):
                    if a==0 and k!='gtcrn': continue
                    m=(a*z+(1-a)*y).astype('float32')
                    out.write(json.dumps(dict(i=int(i),noise=kind,snr=snr,enh=k,a=a,ref=r.txt,hyp=asr(m)),ensure_ascii=False)+'\n')
                    F.append((i,kind,snr,k,a,feats(m,S,*P),lab))
    np.savez(f'{W}/wav/{i}.npz',ref=r.txt,**{k:(np.clip(v,-1,1)*32767).astype('int16') for k,v in sv.items()}); out.flush()
pickle.dump(F,open(f'{W}/mixf_{shard}.pkl','wb')); print('done',shard)
