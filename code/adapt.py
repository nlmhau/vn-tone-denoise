# within-utterance adaptive mixing: X = a(t,f)*Enh + (1-a(t,f))*Noisy
import numpy as np, parselmouth
from scipy.signal import stft,istft
from scipy.ndimage import uniform_filter
SR=16000; KW=dict(fs=SR,nperseg=512,noverlap=384)
CFG={f'fixed_{a}':('fixed',a) for a in(.25,.4,.5,.6,.75)}
for fc in(1000,2000):
    for lo,hi in((.75,.25),(.75,.5),(.9,.5),(.5,.75)): CFG[f'band{fc}_{lo}_{hi}']=('band',fc,lo,hi)      # weight below / above fc
for v,u in((.75,.25),(.75,.5),(.5,.25),(.5,.75),(.25,.75)): CFG[f'voice_{v}_{u}']=('voice',v,u)            # weight voiced / unvoiced
for lo,hi in((.25,.75),(.5,.9),(.1,.9)):
    for sg in(1,-1): CFG[f'tfsnr_{lo}_{hi}_{"up" if sg>0 else "down"}']=('tf',lo,hi,sg)                    # weight rises/falls with local SNR
for sg in(1,-1): CFG[f'frame_.25_.75_{"up" if sg>0 else "down"}']=('frame',.25,.75,sg)
class Mixer:
    def __init__(s,y,e,male):
        s.n=len(y); s.f,s.t,s.Y=stft(y,**KW); s.E=stft(e,**KW)[2]; PE,PR=abs(s.E)**2,abs(s.Y-s.E)**2
        s.xi=10*np.log10((uniform_filter(PE,(5,5))+1e-10)/(uniform_filter(PR,(5,5))+1e-10)); s.fx=10*np.log10((PE.sum(0)+1e-9)/(PR.sum(0)+1e-9))
        p=parselmouth.Sound(e.astype('float64'),SR).to_pitch_ac(time_step=.01,pitch_floor=65 if male else 100,pitch_ceiling=350 if male else 500)
        s.v=uniform_filter(np.interp(s.t,p.xs(),(p.selected_array['frequency']>0).astype(float)),5)
    def __call__(s,c):
        k=c[0]
        if k=='fixed': a=np.full(s.Y.shape,c[1])
        elif k=='band': g=1/(1+np.exp((s.f-c[1])/100)); a=np.repeat((c[3]+(c[2]-c[3])*g)[:,None],s.Y.shape[1],1)
        elif k=='voice': a=np.repeat((c[2]+(c[1]-c[2])*s.v)[None],s.Y.shape[0],0)
        elif k=='tf': a=c[1]+(c[2]-c[1])/(1+np.exp(-c[3]*s.xi/5))
        else: a=np.repeat((c[1]+(c[2]-c[1])/(1+np.exp(-c[3]*s.fx/5)))[None],s.Y.shape[0],0)
        x=istft(a*s.E+(1-a)*s.Y,**KW)[1][:s.n]; return np.pad(x,(0,s.n-len(x))).astype('float32')
