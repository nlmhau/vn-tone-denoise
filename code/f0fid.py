# how close is the pitch of a processed signal to the pitch of the clean recording? docs/protocol_intervention.md, part C.
# tracks(): one signal -> arrays on a common 10 ms grid; measures(): compares with the clean recording inside the syllables
import numpy as np; SR=16000
def grid(n): return .005+.01*np.arange(n//160)
def praat(x,lo,hi):
    """voiced pitch (0 = unvoiced) with the settings of the tone features, pitch without the voicing decision, harmonics-to-noise ratio"""
    import parselmouth; from parselmouth.praat import call
    s=parselmouth.Sound(x.astype('float64'),SR); t=grid(len(x)); at=lambda T,v: v[np.clip(np.round((t-T[0])/.01).astype(int),0,len(v)-1)]
    p=s.to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi); f=at(p.xs(),p.selected_array['frequency'])
    q=s.to_pitch_ac(time_step=.01,pitch_floor=lo,pitch_ceiling=hi,silence_threshold=0.,voicing_threshold=0.); u=at(q.xs(),q.selected_array['frequency'])
    h=s.to_harmonicity_cc(time_step=.01,minimum_pitch=lo); return f.astype('float32'),u.astype('float32'),np.clip(at(h.xs(),h.values[0]),-20,40).astype('float32')
def semis(a,b): return 12*np.log2(np.maximum(a,1e-3)/np.maximum(b,1e-3))
def ref_frames(clean_f,other_f,n,syl):
    """frames inside a syllable, voiced in the clean recording, on which the two trackers agree within half a semitone"""
    t=grid(n); ins=np.zeros(len(t),bool)
    for a,b in syl: ins|=(t>=a)&(t<=b)
    v=clean_f>0
    return ins,ins&v&(np.abs(semis(clean_f,other_f))<=.5) if other_f is not None else ins&v
def measures(ins,ref,cf,ch,f,u,h,syl,n):
    """counts, so that sentences can be pooled. cf/ch: clean pitch and HNR; f: pitch with voicing decision, u: pitch without it, h: HNR"""
    d=np.abs(semis(u,cf)); vc=ins&(cf>0); uv=ins&(cf<=0); both=vc&(f>0); g=np.abs(f/np.maximum(cf,1)-1)>.2; o=dict(ref=int(ref.sum()),hit50=int((ref&(d<=.5)).sum()),hit100=int((ref&(d<=1)).sum()),octave=int((ref&(d>6)).sum()),voiced=int(vc.sum()),unvoiced=int(uv.sum()),miss=int((vc&(f<=0)).sum()),false=int((uv&(f>0)).sum()),both=int(both.sum()),gross=int((both&g).sum()),found=int((vc&(f>0)&(np.abs(semis(f,cf))<=1)).sum()),hnr=float(np.abs(h-ch)[vc].sum()),hnrd=float((h-ch)[vc].sum()))
    fine=both&~g; o['fine']=int(fine.sum()); o['fine_abs']=float(np.abs(semis(f,cf))[fine].sum()); t=grid(n); r=[]
    for a,b in syl:
        k=ref&(t>=a)&(t<=b)
        if k.sum()>=6:
            x,y=np.log2(cf[k]),np.log2(np.maximum(u[k],1)); sx,sy=x.std(),y.std()
            if sx>.01: r.append(float(((x-x.mean())*(y-y.mean())).mean()/(sx*sy)) if sy>1e-6 else 0.)
    o['contours']=len(r); o['contour_r']=float(np.sum(r)); return o
