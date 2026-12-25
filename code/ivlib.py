# helpers of the intervention experiment (docs/protocol_intervention.md); no side effects at import
import re,json,numpy as np
SR=16000; FADE=160                                            # 10 ms cross-fade at every region boundary
_T=re.compile('[˥˦˧˨˩ˀ]+$'); VOW=lambda p: bool(_T.search(p))
def syllable_regions(tiers):
    """MFA output of one recording -> [(word, onset start, rhyme start, end)]. The onset is every consonant before the glide or vowel; a glottal stop written as an empty onset counts as rhyme.
    Words without a phone alignment (foreign words) are left out."""
    W=[e for e in tiers['words']['entries'] if e[2] and e[2] not in('<eps>',)]; P=tiers['phones']['entries']; out=[]
    for a,b,w in W:
        ph=[(s,e,x) for s,e,x in P if s>=a-1e-6 and e<=b+1e-6 and x not in('sil','sp','')]
        if not ph or not any(VOW(x) for *_,x in ph): out.append((w,None,None,None)); continue
        k=next(i for i,(*_,x) in enumerate(ph) if VOW(x))
        if k>0 and ph[k-1][2]=='w': k-=1    # medial glide belongs to the rhyme
        if k==1 and ph[0][2]=='ʔ': k=0
        out.append((w,ph[0][0],ph[k][0],ph[-1][1]))
    return out
def region_masks(S,n):
    """partition of the samples into O (onsets), R (rhymes), P (everything else) and M (the middle of each rhyme, as long as the onset of the same syllable). Raised-cosine edges of 10 ms."""
    z=lambda: np.zeros(n+2*FADE,'float32'); O,R,M=z(),z(),z(); f=lambda t:int(round(t*SR))+FADE
    for w,a,r,b in S:
        if a is None: continue
        O[f(a):f(r)]=1; R[f(r):f(b)]=1; d=min(f(r)-f(a),f(b)-f(r)); c=(f(r)+f(b))//2
        if d>0: M[c-d//2:c-d//2+d]=1
    k=np.hanning(FADE+2)[1:-1]; k=(k/k.sum()).astype('float32'); sm=lambda m: np.convolve(m,k,'same')[FADE:-FADE].astype('float32')
    O,R,M=sm(O),sm(R),sm(M); return dict(O=O,R=R,P=np.clip(1-O-R,0,1),M=M)
def stretch_masks(S,n):
    """part T1: the onset stretch moved by -20, -10, +10 and +20 ms (Oa, Ob, Oc, Od), and the first (S) and the last (L) part of each rhyme, as long as the onset of the same syllable (M of region_masks is the middle part). Raised-cosine edges of 10 ms."""
    f=lambda t:int(round(t*SR))+FADE; D={q:np.zeros(n+2*FADE,'float32') for q in('Oa','Ob','Oc','Od','S','L')}
    for w,a,r,b in S:
        if a is None: continue
        d=min(f(r)-f(a),f(b)-f(r))
        for q,ms in(('Oa',-20),('Ob',-10),('Oc',10),('Od',20)): s=ms*SR//1000; D[q][max(0,f(a)+s):max(0,f(r)+s)]=1
        if d>0: D['S'][f(r):f(r)+d]=1; D['L'][f(b)-d:f(b)]=1
    k=np.hanning(FADE+2)[1:-1]; k=(k/k.sum()).astype('float32'); return {q:np.convolve(m,k,'same')[FADE:-FADE].astype('float32') for q,m in D.items()}
def slow_fast(t,q,half=.5):
    """part T2: a pitch contour (times in s, Hz; voiced frames only) -> (slow part, fast part) in Hz. Slow: mean of log Hz over the voiced frames within `half` seconds on either side; fast: the rest, around the median."""
    if len(t)==0: return q,q
    l=np.log(q); s=np.array([l[np.abs(t-x)<=half].mean() for x in t]); return np.exp(s),np.exp(l-s+np.median(l))
def swap(base,other,m): return (base*(1-m)+other*m).astype('float32')
# ---- source and filter with the WORLD vocoder
def world_parts(x,lo,hi,f0=None):
    import pyworld as pw
    x=x.astype('float64'); t=None
    if f0 is None: f0,t=pw.harvest(x,SR,f0_floor=lo,f0_ceil=hi,frame_period=5.); f0=pw.stonemask(x,f0,t,SR)
    else: t=np.arange(len(f0))*.005
    return f0,pw.cheaptrick(x,f0,t,SR,f0_floor=60.,fft_size=1024),pw.d4c(x,f0,t,SR,fft_size=1024)
def world_syn(f0,sp,ap,n):
    import pyworld as pw
    y=pw.synthesize(np.ascontiguousarray(f0),np.ascontiguousarray(sp),np.ascontiguousarray(ap),SR,5.).astype('float32'); return np.pad(y,(0,max(0,n-len(y))))[:n]
# ---- pitch only, with overlap-add (Praat manipulation)
def psola(x,lo,hi,tier=None):
    """tier: None = own pitch; (times, Hz) = target contour"""
    import parselmouth; from parselmouth.praat import call
    s=parselmouth.Sound(x.astype('float64'),SR); m=call(s,'To Manipulation',.01,lo,hi)
    if tier is not None:
        t,f=tier
        if len(t)==0: return x.astype('float32')
        p=call('Create PitchTier','t',0,s.xmax)
        for a,b in zip(t,f): call(p,'Add point',float(a),float(b))
        call([p,m],'Replace pitch tier')
    y=call(m,'Get resynthesis (overlap-add)').values[0].astype('float32'); return np.pad(y,(0,max(0,len(x)-len(y))))[:len(x)]
def praat_pitch(x,lo,hi):
    import parselmouth
    p=parselmouth.Sound(x.astype('float64'),SR).to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi); return p.xs(),p.selected_array['frequency']
def world_env(x,f0):
    """spectral envelope of x (CheapTrick), analysed with a given pitch track"""
    import pyworld as pw
    return pw.cheaptrick(x.astype('float64'),np.ascontiguousarray(f0),np.arange(len(f0))*.005,SR,f0_floor=60.,fft_size=1024)
def world_ap(x,f0):
    """band aperiodicity of x (D4C), analysed with a given pitch track; threshold 0: D4C does not overrule the voicing of that track"""
    import pyworld as pw
    return pw.d4c(x.astype('float64'),np.ascontiguousarray(f0),np.arange(len(f0))*.005,SR,threshold=0.,fft_size=1024)
# ---- what an enhancer does to the magnitude spectrum, split into a broad part (level of the frame and smooth shape over frequency) and a fine part (harmonics and other narrow detail); the phase stays that of the noisy signal
NF,HOP=1024,128; WIN=np.sqrt(np.hanning(NF+1)[:-1]).astype('float32')
def stft(x):
    p=np.r_[np.zeros(NF),x,np.zeros(NF+HOP)]; k=(len(p)-NF)//HOP+1; return np.fft.rfft(p[np.arange(k)[:,None]*HOP+np.arange(NF)[None]]*WIN,axis=1)
def istft(S,n):
    f=np.fft.irfft(S,NF,axis=1)*WIN; o=np.zeros((len(f)-1)*HOP+NF); w=np.zeros_like(o)
    for i in range(len(f)): o[i*HOP:i*HOP+NF]+=f[i]; w[i*HOP:i*HOP+NF]+=WIN**2
    return (o/np.maximum(w,1e-6))[NF:NF+n].astype('float32')
def gain_split(N,E,cut=.0019,floor=-50.):
    """N, E: spectra of the noisy and of the enhanced signal. Log gain per frame and bin (dB, not below `floor`) -> (broad, fine), broad = cepstral lags below `cut` seconds; their sum is the gain"""
    A,B=np.abs(N),np.abs(E); eps=1e-4*np.sqrt((A**2).mean())+1e-9; G=np.maximum(20*np.log10((B+eps*10**(floor/20))/(A+eps)),floor); c=np.fft.irfft(G,NF,axis=1); q=np.minimum(np.arange(NF),NF-np.arange(NF))/SR
    b=np.fft.rfft(c*(q<cut),axis=1).real; return b,G-b
def gain_apply(N,n,g): return istft(N*10**(g/20),n)
