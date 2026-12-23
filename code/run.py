import sys,glob,json,time,os,numpy as np,pandas as pd,soundfile as sf,parselmouth,sherpa_onnx as s,zlib
from math import gcd
from scipy.signal import resample_poly,correlate
from pesq import pesq
from pystoi import stoi
W,shard,nsh,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); SR=16000
ENV=['rain','wind','engine','washing_machine','vacuum_cleaner','train','car_horn','thunderstorm']
def load(p):
    x,sr=sf.read(p,dtype='float32'); x=x.mean(1) if x.ndim>1 else x
    if sr!=SR: g=gcd(sr,SR); x=resample_poly(x,SR//g,sr//g)
    return x.astype('float32')
t=pd.read_csv(f'{W}/fleurs/vi_vn/test.tsv',sep='\t',header=None,quoting=3,usecols=[0,1,3,6],names=['id','f','raw','txt','ch','n','g'])
t=t[~t.txt.str.contains(r'[0-9fjwz%$]')]                    # no digits / obvious foreign words
def rsnr(f):
    x=load(f'{W}/fleurs/vi_vn/audio/test/{f}'); e=10*np.log10((x[:len(x)//320*320].reshape(-1,320)**2).mean(1)+1e-12); return np.percentile(e,95)-np.percentile(e,8)
t['rs']=[rsnr(f) for f in t.f]
t=t.sort_values('rs',ascending=False).drop_duplicates('id'); 
if shard==0: print('unique sentences',len(t),'with >=32dB',(t.rs>=32).sum(),flush=True)
t=t[t.rs>=32].sample(frac=1,random_state=0).head(N).reset_index(drop=True)
dev=sorted(glob.glob(f'{W}/fleurs/vi_vn/audio/dev/*.wav'))
esc=pd.read_csv(glob.glob(f'{W}/esc/*/meta/esc50.csv')[0]); escd=glob.glob(f'{W}/esc/*/audio')[0]
def noise(kind,n,rng):
    if kind=='babble':
        out=np.zeros(n,'float32')
        for p in rng.choice(dev,6,replace=False):
            y=load(p); y=y/(np.sqrt((y**2).mean())+1e-9); out+=np.resize(np.roll(y,rng.integers(len(y))),n)
        return out,'babble'
    c=rng.choice(ENV); fs=rng.permutation(esc[esc.category==c].filename.values)
    parts=[];L=0
    for f in fs:
        y=load(f'{escd}/{f}')
        if (y**2).mean()<1e-7: continue
        parts.append(y/np.sqrt((y**2).mean())); L+=len(y)
        if L>=n: break
    return np.resize(np.concatenate(parts),n),c
def den(kind):
    m=s.OfflineSpeechDenoiserModelConfig(num_threads=1)
    if kind=='gtcrn': m.gtcrn.model=f'{W}/models/gtcrn.onnx'
    else: m.dpdfnet.model=f'{W}/models/dpdfnet2.onnx'
    return s.OfflineSpeechDenoiser(s.OfflineSpeechDenoiserConfig(model=m))
D={k:den(k) for k in('gtcrn','dpdfnet2')}
Z=f'{W}/models/sherpa-onnx-zipformer-vi-int8-2025-04-20'
R=s.OfflineRecognizer.from_transducer(encoder=f'{Z}/encoder-epoch-12-avg-8.int8.onnx',decoder=f'{Z}/decoder-epoch-12-avg-8.onnx',joiner=f'{Z}/joiner-epoch-12-avg-8.int8.onnx',tokens=f'{Z}/tokens.txt',num_threads=1)
def asr(x):
    st=R.create_stream(); st.accept_waveform(SR,x); R.decode_stream(st); return st.result.text
def align(y,ref):
    L=min(len(y),len(ref)); c=correlate(y[:L],ref[:L],method='fft'); m=800; mid=L-1
    k=int(np.argmax(c[mid-m:mid+m+1]))-m
    y=y[k:] if k>0 else np.r_[np.zeros(-k,'float32'),y]
    return np.pad(y,(0,max(0,len(ref)-len(y))))[:len(ref)].astype('float32'),k
def f0(x,lo,hi):
    return parselmouth.Sound(x.astype('float64'),SR).to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi).selected_array['frequency']
def enh(k,x):
    o=D[k](x,SR); y=np.asarray(o.samples,'float32')
    if o.sample_rate!=SR: g=gcd(o.sample_rate,SR); y=resample_poly(y,SR//g,o.sample_rate//g).astype('float32')
    return align(y,x)
out=open(f'{W}/res_{shard}.jsonl','w'); T=time.time()
for i,r in t.iterrows():
    if i%nsh!=shard: continue
    x=load(f'{W}/fleurs/vi_vn/audio/test/{r.f}'); x=x/np.abs(x).max()*.5
    lo,hi=(65,350) if r.g=='MALE' else (100,500)
    fc=f0(x,lo,hi)
    def emit(kind,cat,snr,proc,y,lag=0):
        fy=f0(y,lo,hi); L=min(len(fc),len(fy)); a,b=fc[:L],fy[:L]; v=a>0; vv=v&(b>0)
        d=np.abs(12*np.log2(b[vv]/a[vv])) if vv.any() else np.array([0.])
        rec=dict(i=int(i),g=r.g,ref=r.txt,f=r.f,rs=float(r.rs),noise=kind,cat=cat,snr=snr,proc=proc,lag=lag,hyp=asr(y),nv=int(v.sum()),miss=int((v&(b==0)).sum()),gross=int((d>3).sum()),nvv=int(vv.sum()),fine=float((d[d<=3]**2).sum()))
        if proc!='clean':
            try: rec['pesq']=float(pesq(SR,x,y,'wb'))
            except Exception: rec['pesq']=None
            rec['stoi']=float(stoi(x,y,SR))
        out.write(json.dumps(rec,ensure_ascii=False)+'\n')
    emit('none','none',99,'clean',x)
    for k in D: y,l=enh(k,x); emit('none','none',99,k,y,l)
    for kind in('env','babble'):
        rng=np.random.default_rng(zlib.crc32(f'{r.f}{kind}'.encode())); n,cat=noise(kind,len(x),rng)
        n=n*np.sqrt((x**2).mean()/(n**2).mean())
        for snr in(0,5):
            y=x+n*10**(-snr/20); m=np.abs(y).max(); y=(y/max(1,m)).astype('float32')
            emit(kind,cat,snr,'noisy',y)
            for k in D: z,l=enh(k,y); emit(kind,cat,snr,k,z,l)
    out.flush()
print(shard,len(t),round(time.time()-T,1))
