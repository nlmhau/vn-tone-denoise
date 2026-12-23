# shared helpers for the v2 tone pipeline (no side effects at import)
import os,re,glob,zlib,unicodedata as u,numpy as np,pandas as pd,soundfile as sf,parselmouth
from math import gcd; from scipy.signal import resample_poly,correlate
SR=16000; TONES=['ngang','huyền','sắc','hỏi','ngã','nặng']; TM={'\u0300':'huyền','\u0301':'sắc','\u0309':'hỏi','\u0303':'ngã','\u0323':'nặng'}
ENV=['rain','wind','engine','washing_machine','vacuum_cleaner','train','car_horn','thunderstorm']
SYL=re.compile(r'(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdđghklmnpqrstvx])?[aăâeêioôơuưy]{1,3}(ch|ng|nh|[cmnpt])?')
def sp(w):
    d=u.normalize('NFD',w); t=[TM[c] for c in d if c in TM]; return u.normalize('NFC',''.join(c for c in d if c not in TM)).replace('qui','quy'),(t or ['ngang'])[0]
def load(p):
    x,sr=sf.read(p,dtype='float32'); x=x.mean(1) if x.ndim>1 else x
    if sr!=SR: g=gcd(sr,SR); x=resample_poly(x,SR//g,sr//g)
    return x.astype('float32')
def syllables(a):
    # a: one entry of the CTC alignment -> [(start,end,tone)] for well-formed Vietnamese syllables
    out=[]
    for w,c in zip(a['words'],a['al']):
        b,t=sp(w)
        if c and SYL.fullmatch(b) and (b[-1] not in 'cpt' and not b.endswith('ch') or t in('sắc','nặng')): out.append((c[0][0],c[-1][1],t))
    return out
_mel=None
def melfb(n=40,nfft=400):
    f=np.linspace(0,SR/2,nfft//2+1); m=lambda h:2595*np.log10(1+h/700); e=700*(10**(np.linspace(m(60),m(7600),n+2)/2595)-1); B=np.zeros((n,len(f)))
    for i in range(n): B[i]=np.clip(np.minimum((f-e[i])/(e[i+1]-e[i]),(e[i+2]-f)/(e[i+2]-e[i+1])),0,None)
    return B.astype('float32')
def frames(y,g):
    # 10 ms frames -> P (n,5): F0 in semitones re utterance median, voiced, pitch strength, energy dB re max, HNR ; M (n,40) log-mel, mean-normalised
    global _mel
    lo,hi=(65,350) if g=='MALE' else (100,500); n=len(y)//160; tt=.005+.01*np.arange(n); s=parselmouth.Sound(y.astype('float64'),SR)
    p=s.to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi); f=p.selected_array['frequency']; q=p.selected_array['strength']; T0=p.xs(); v=f>0
    med=np.median(f[v]) if v.any() else 150.; st=12*np.log2(np.maximum(f,1)/med); fi=np.interp(tt,T0[v],st[v]) if v.any() else np.zeros(n)
    vv=np.interp(tt,T0,v.astype(float))>.5; qq=np.interp(tt,T0,np.minimum(q,1.5))
    h=s.to_harmonicity_cc(time_step=.01,minimum_pitch=lo); hv=np.clip(h.values[0],-20,40); hh=np.interp(tt,h.xs(),hv)
    pad=np.r_[np.zeros(120,'float32'),y,np.zeros(400,'float32')]; idx=np.arange(n)[:,None]*160+np.arange(400)[None]; F=pad[idx]*np.hanning(400).astype('float32'); S=np.abs(np.fft.rfft(F,axis=1))**2
    e=10*np.log10(S.sum(1)/400+1e-10); e=e-e.max()
    if _mel is None: _mel=melfb()
    M=np.log(S@_mel.T+1e-6); M=M-M.mean(0)
    return np.c_[fi/6,vv,qq,e/30,hh/20].astype('float16'),M.astype('float16')
class Noise:
    def __init__(s,W):
        s.dev=sorted(glob.glob(f'{W}/fleurs/vi_vn/audio/dev/*.wav')); s.esc=pd.read_csv(glob.glob(f'{W}/esc/*/meta/esc50.csv')[0]); s.escd=glob.glob(f'{W}/esc/*/audio')[0]
    def __call__(s,kind,n,rng):
        if kind=='babble':
            out=np.zeros(n,'float32')
            for p in rng.choice(s.dev,6,replace=False):
                y=load(p); y=y/(np.sqrt((y**2).mean())+1e-9); out+=np.resize(np.roll(y,rng.integers(len(y))),n)
            return out
        c=rng.choice(ENV); parts=[];L=0
        for f in rng.permutation(s.esc[s.esc.category==c].filename.values):
            y=load(f'{s.escd}/{f}')
            if (y**2).mean()<1e-7: continue
            parts.append(y/np.sqrt((y**2).mean())); L+=len(y)
            if L>=n: break
        return np.resize(np.concatenate(parts),n)
class Enh:
    def __init__(s,W):
        import sherpa_onnx as so; s.D={}
        for k in('gtcrn','dpdfnet2'):
            m=so.OfflineSpeechDenoiserModelConfig(num_threads=1)
            if k=='gtcrn': m.gtcrn.model=f'{W}/models/gtcrn.onnx'
            else: m.dpdfnet.model=f'{W}/models/dpdfnet2.onnx'
            s.D[k]=so.OfflineSpeechDenoiser(so.OfflineSpeechDenoiserConfig(model=m))
    def __call__(s,k,x):
        o=s.D[k](x,SR); y=np.asarray(o.samples,'float32')
        if o.sample_rate!=SR: g=gcd(o.sample_rate,SR); y=resample_poly(y,SR//g,o.sample_rate//g).astype('float32')
        L=min(len(y),len(x)); c=correlate(y[:L],x[:L],method='fft'); m=800; mid=L-1; d=int(np.argmax(c[mid-m:mid+m+1]))-m
        y=y[d:] if d>0 else np.r_[np.zeros(-d,'float32'),y]; return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)].astype('float32')
