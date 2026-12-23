# turn per-utterance frame features into fixed +-0.4 s windows centred on each syllable
import numpy as np,pickle,glob; from tcommon import TONES
H=40; PADP=np.array([0,0,0,-3,-1],'float16')
def windows(D):
    XP=[];XM=[];XX=[];Y=[];DU=[];meta=[]
    for key,d in D.items():
        S=d['syl']
        if not S: continue
        for cond,(P,M) in d['cond'].items():
            n=len(P); Pp=np.concatenate([np.tile(PADP,(H,1)),P,np.tile(PADP,(H,1))]); Mp=np.pad(M,((H,H),(0,0))); tt=(np.arange(-H,n+H)+.5)/100
            oth=np.zeros(n+2*H,bool); val=(tt>0)&(tt<n/100)
            for a,b,_ in S: oth|=(tt>=a)&(tt<=b)
            for j,(a,b,t) in enumerate(S):
                c=min(max(int(round((a+b)/2*100)),0),n-1); sl=slice(c,c+2*H+1); ins=(tt[sl]>=a)&(tt[sl]<=b)
                XP.append(Pp[sl]); XM.append(Mp[sl]); XX.append(np.c_[ins,oth[sl]&~ins,val[sl]]); Y.append(TONES.index(t)); DU.append(b-a); meta.append((key,cond,j))
    return dict(P=np.stack(XP),M=np.stack(XM),X=np.stack(XX).astype('float16'),y=np.array(Y),dur=np.array(DU,'float32'),meta=meta)
def load(W,mode):
    D={}
    for f in sorted(glob.glob(f'{W}/t2/f_{mode}.*.pkl')): D.update(pickle.load(open(f,'rb')))
    return D
def v1feats(D):
    # v1-style 53 summary features on the new boundaries (for the ablation)
    X=[];Y=[];meta=[]
    for key,d in D.items():
        for cond,(P,M) in d['cond'].items():
            P=P.astype('float32'); T0=(np.arange(len(P))+.5)/100
            for j,(a,b,t) in enumerate(d['syl']):
                a2,b2=a-.04,b+.06; g=np.linspace(a2,b2,12); X.append(np.r_[np.interp(g,T0,P[:,0]*6),np.interp(g,T0,P[:,1]),np.interp(g,T0,P[:,2]),np.interp(g,T0,P[:,3]*30),b2-a2,np.interp([a2-.1,a2-.05,b2+.05,b2+.1],T0,P[:,0]*6)]); Y.append(t); meta.append((key,cond,j))
    return np.array(X,'float32'),np.array(Y),meta
