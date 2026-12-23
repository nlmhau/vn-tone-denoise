# trial of a third enhancer (HarmoChrono) on DEVELOPMENT speakers only (VIVOS train split); the 500 test sentences are not touched
# usage: hc_try.py W utterances_per_speaker [preset] ; needs the HarmoChrono source on PYTHONPATH
import sys,os,re,time,zlib,unicodedata as u,numpy as np,pandas as pd; W=sys.argv[1]; NS=int(sys.argv[2]); PRE=sys.argv[3] if len(sys.argv)>3 else 'base_16k'; import tcommon as c, sherpa_onnx as s
from harmochrono import VoiceIsolator
hc=VoiceIsolator.from_pretrained(PRE,device='cpu',variant='int8',threads=2,revision='e9262370079b3ab80a59e26f38d2263635498d32'); print('preset',PRE,'model sr',hc.sample_rate,flush=True)
Z=f'{W}/models/sherpa-onnx-zipformer-vi-int8-2025-04-20'; R=s.OfflineRecognizer.from_transducer(encoder=f'{Z}/encoder-epoch-12-avg-8.int8.onnx',decoder=f'{Z}/decoder-epoch-12-avg-8.onnx',joiner=f'{Z}/joiner-epoch-12-avg-8.int8.onnx',tokens=f'{Z}/tokens.txt',num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip().split()
def ed(r,h):
    d=np.arange(len(h)+1)
    for i,a in enumerate(r):
        p=d.copy(); d[0]=i+1
        for j,b in enumerate(h): d[j+1]=min(p[j]+(a!=b),p[j+1]+1,d[j]+1)
    return int(d[-1])
q=pd.read_csv(W+'/t2/train.csv'); q=q[(q.split=='dev')&(q.corpus=='vivos')&(q.txt.str.split().str.len()>=6)]; q=q.groupby('spk').head(NS); E=c.Enh(W); N=c.Noise(W); rows=[]; th=0; ta=0
def hcx(y):
    o=hc.process_array(y,16000); L=min(len(o),len(y)); return np.pad(o[:L],(0,len(y)-L)).astype('float32')
for n,r in enumerate(q.itertuples()):
    x=c.load(os.path.join(W,r.path)); x=x/(np.abs(x).max()+1e-9)*.5; ref=cl(r.txt)
    def add(kind,snr,p,y): rows.append(dict(key=r.key,spk=r.spk,noise=kind,snr=snr,proc=p,n=len(ref),e=ed(ref,cl(asr(y)))))
    add('none',99,'clean',x); add('none',99,'hc',hcx(x))
    for kind in('env','babble'):
        rng=np.random.default_rng(zlib.crc32(f'{r.key}{kind}'.encode())); nz=N(kind,len(x),rng); nz=nz*np.sqrt((x**2).mean()/(nz**2).mean())
        for snr in(0,5):
            y=x+nz*10**(-snr/20); y=(y/max(1,np.abs(y).max())).astype('float32'); add(kind,snr,'noisy',y); add(kind,snr,'gtcrn',E('gtcrn',y)); d=E('dpdfnet2',y); add(kind,snr,'dpdfnet2',d); add(kind,snr,'mix50_dpdf',.5*d+.5*y)
            t=time.time(); h=hcx(y); th+=time.time()-t; ta+=len(y)/16000; add(kind,snr,'hc',h); add(kind,snr,'mix50_hc',(.5*h+.5*y).astype('float32'))
    if n%10==0: print(n,len(q),'hc RTF',round(th/ta,2),flush=True)
d=pd.DataFrame(rows); d.to_json(f'{W}/t2/hc_try_{PRE}.jsonl',orient='records',lines=True); print('utterances',d.key.nunique(),'speakers',d.spk.nunique(),'words',d[d.proc=='clean'].n.sum(),'hc RTF 1 process',round(th/ta,2))
g=d.groupby(['noise','snr','proc'])[['e','n']].sum(); print((100*g.e/g.n).unstack().round(1).to_string())
K=np.sort(d.key.unique()); B=np.random.default_rng(0).integers(len(K),size=(4000,len(K))); x=d[d.noise!='none']
for nm,xx in[('pooled 4 conditions',x)]+[(f'{a} {b} dB',v) for (a,b),v in x.groupby(['noise','snr'])]:
    P={p:v.groupby('key')[['e','n']].sum().reindex(K).values for p,v in xx.groupby('proc')}; f=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); o=lambda z:100*z[:,0].sum()/z[:,1].sum()
    print(nm,'| noisy',round(o(P['noisy']),1),'|',' | '.join(f"{p} {o(P[p])-o(P['noisy']):+.1f} [{np.percentile(f(P[p])-f(P['noisy']),2.5):+.1f},{np.percentile(f(P[p])-f(P['noisy']),97.5):+.1f}]" for p in('gtcrn','dpdfnet2','hc','mix50_dpdf','mix50_hc')))
