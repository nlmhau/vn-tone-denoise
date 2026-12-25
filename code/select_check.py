# Part T3 of docs/protocol_intervention.md: how selective are the interventions? Measurements only, no test.
# usage: select_check.py <work dir with kg/audio/part*.npz and kg/score/meta.json> <repo root> [number of sentences, default every fifth of the 500] [processes, default 4]
#   -> results/intervention/selectivity.json
# The signals of parts A, B and S are made again by ivlib.py from the stored clips (same versions of Praat and WORLD as in the notebooks), and two signals of a clip are compared over the frames inside syllables:
#   pitch        among the frames voiced in the clean recording, % in which the two signals differ by more than 50 cents or only one of them is voiced (Praat, autocorrelation, 10 ms)
#   voicing      % of frames with a different voicing decision
#   envelope     mel-cepstral distance in dB: root-mean-square difference of the two log-mel spectra after cepstral smoothing (25-ms windows every 10 ms, 40 mel bands up to 8 kHz, coefficients 1 to 12, so without the level):
#                (20 / ln 10) * sqrt(2 * sum of squared differences of c_1..c_12), with ln|S(m)| = c_0 + 2 * sum_k c_k cos(pi k (m + 1/2) / 40)
#   level        absolute difference of the root-mean-square level in dB
#   periodicity  absolute difference of the mean harmonics-to-noise ratio in dB (Praat, cross-correlation), frames voiced in the clean recording and defined in both signals
import sys,os,json,glob,zipfile,time,warnings,numpy as np
warnings.filterwarnings('ignore'); WK,RT=sys.argv[1:3]; STEP=int(sys.argv[3]) if len(sys.argv)>3 else 5; NP=int(sys.argv[4]) if len(sys.argv)>4 else 4
sys.path.insert(0,RT+'/code'); import ivlib as L
SR=16000; CO=[f'{a}_{b}' for a in('env','babble') for b in(0,5)]
ME=json.load(open(WK+'/kg/score/meta.json')); GEN=ME['g']; RG=json.load(open(RT+'/results/intervention/regions_500.json'))
PARTS={}
for f in sorted(glob.glob(WK+'/kg/audio/part*.npz')):
    for q in zipfile.ZipFile(f).namelist(): PARTS.setdefault(int(q.split('|')[0]),f)
# ---- measures
def mel_bank(nfft=512,nm=40,lo=0.,hi=8000.):
    hz=lambda m:700*(10**(m/2595)-1); mel=lambda f:2595*np.log10(1+f/700); p=hz(np.linspace(mel(lo),mel(hi),nm+2)); fr=np.arange(nfft//2+1)*SR/nfft; B=np.zeros((nm,len(fr)))
    for k in range(nm): a,b,c=p[k:k+3]; B[k]=np.clip(np.minimum((fr-a)/(b-a),(c-fr)/(c-b)),0,None)
    return B
MB=mel_bank(); DCT=np.array([[np.cos(np.pi*k*(2*n+1)/80) for n in range(40)] for k in range(1,13)])/80          # applied to the log power: c_k = (1/40) * sum_m ln|S(m)| cos(...)
def cep(x):
    """mel cepstra 1..12 per 10-ms frame; frame k is centred at 12.5 ms + k * 10 ms"""
    k=(len(x)-400)//160+1; F=x[np.arange(k)[:,None]*160+np.arange(400)[None]]*np.hanning(400); P=np.abs(np.fft.rfft(F,512,axis=1))**2; return np.log(np.maximum(P@MB.T,1e-10))@DCT.T
def pitch(x,lo,hi): t,f=L.praat_pitch(x,lo,hi); return t,f
def hnr(x,lo):
    import parselmouth
    h=parselmouth.Sound(x.astype('float64'),SR).to_harmonicity_cc(time_step=.01,minimum_pitch=lo,silence_threshold=.1,periods_per_window=1.); return h.xs(),h.values[0]
def inside(t,S): m=np.zeros(len(t),bool); [m.__setitem__((t>=a)&(t<=b),True) for w,a,r,b in S if a is not None]; return m
class Sig:
    """one signal of a clip with everything measured once"""
    def __init__(s,x,lo,hi,S):
        s.x=x.astype('float32'); s.t,s.f=pitch(x,lo,hi); s.c=cep(s.x); s.th,s.h=hnr(x,lo); m=inside(np.arange(len(x))/SR,S); s.rms=10*np.log10(float((s.x[m].astype('float64')**2).mean())+1e-12)
def compare(a,b,clean,S):
    tin=inside(a.t,S); v=tin&(clean.f>0); va,vb=a.f>0,b.f>0; n=min(len(a.f),len(b.f)); assert len(a.f)==len(b.f)==len(clean.f)
    both=va&vb; cents=np.zeros(len(a.f)); cents[both]=1200*np.abs(np.log2(a.f[both]/b.f[both])); diff=(va!=vb)|(both&(cents>50))
    k=min(len(a.c),len(b.c)); tc=.0125+.01*np.arange(k); mc=inside(tc,S); mcd=20/np.log(10)*np.sqrt(2*((a.c[:k]-b.c[:k])**2).sum(1))
    cv=np.interp(a.th,clean.t,(clean.f>0).astype(float))>.5; hm=inside(a.th,S)&cv&(a.h>-100)&(b.h>-100)
    return dict(pitch=100*float(diff[v].mean()) if v.any() else np.nan,voicing=100*float((va!=vb)[tin].mean()),envelope=float(mcd[mc].mean()),level=abs(a.rms-b.rms),periodicity=abs(float(a.h[hm].mean()-b.h[hm].mean())) if hm.any() else np.nan,hnr_frames=100*float(hm.sum())/max(1,int((inside(a.th,S)&cv).sum())))
PAIRS=[('pEE','pEC'),('pNN','pNC'),('pEE','pEF'),('pNN','pEE'),('pNC','pEC'),('wEE','wEC'),('wEE','wCE'),('wEE','wCC'),('wEC','wCC'),('wCE','wCC'),('xN','xE'),('N','E'),('pEE','C'),('pEC','C'),('pNN','C'),('pNC','C'),('pEF','C'),('E','C'),('N','C'),('pEE','E'),('pNN','N'),('wEE','E'),('xE','E'),('xN','N')]
def one(i):
    z=np.load(PARTS[i]); F=lambda q:z[q].astype('float32')/32767; x=F(f'{i}|none_99_clean'); n=len(x); lo,hi=(65,350) if GEN[i]=='MALE' else (100,500); S=[(w,)+((None,)*3 if a is None else (a/1000,r/1000,e/1000)) for w,a,r,e in RG[str(i)]]; W=L.world_syn
    t,q=L.praat_pitch(x,lo,hi); v=q>0; md=float(np.median(q[v])) if v.any() else 150.; K=dict(clean=(t[v],q[v]),flat=(t[v],np.full(int(v.sum()),md)))
    fc,spc,apc=L.world_parts(x,lo,hi); aps=L.world_ap(x,fc); C=Sig(x,lo,hi,S); wCC=Sig(W(fc,spc,apc,n),lo,hi,S); m=L.region_masks(S,n); out=[]
    for cd in CO:
        y,e=F(f'{i}|{cd}_noisy'),F(f'{i}|{cd}_dpdfnet2'); assert len(y)==len(e)==n; f,sp,ap=L.world_parts(e,lo,hi)
        D=dict(N=y,E=e,pNN=L.psola(y,lo,hi),pEE=L.psola(e,lo,hi),pNC=L.psola(y,lo,hi,K['clean']),pEC=L.psola(e,lo,hi,K['clean']),pEF=L.psola(e,lo,hi,K['flat']),wEE=W(f,sp,ap,n),wCE=W(fc,L.world_env(e,fc),apc,n),wEC=W(f,L.world_env(x,f),ap,n))
        for a in 'NE': q_=W(fc,L.world_env(D[a],fc),aps,n); D['x'+a]=q_/max(1.,float(np.abs(q_).max()))          # as in cross(): a signal is scaled only if it would clip
        G={a:Sig(q_,lo,hi,S) for a,q_ in D.items()}; G['C']=C; G['wCC']=wCC; r=dict(i=i,cond=cd)
        for a,b in PAIRS: r[f'{a}|{b}']=compare(G[a],G[b],C,S)
        for a,k in(('rEO','O'),('rEM','M')): s=L.swap(y,e,m[k]); r[a]=dict(exchanged=100*float((m[k]>0).mean()),same_outside=bool((s[m[k]==0]==y[m[k]==0]).all()),same_inside=bool(np.allclose(s[m[k]==1],e[m[k]==1])))
        out.append(r)
    return out
if __name__=='__main__':
    import multiprocessing as mp
    I=sorted(PARTS)[::STEP] if STEP>0 else [0]; T0=time.time(); R=[]; print('sentences',len(I),'| processes',NP,flush=True)
    with mp.Pool(NP) as pool:
        for k,o in enumerate(pool.imap_unordered(one,I)):
            R+=o
            if (k+1)%5==0 or k+1==len(I): print(f'{k+1}/{len(I)} sentences, {time.time()-T0:.0f} s',flush=True)
    R.sort(key=lambda r:(r['i'],r['cond'])); J=dict(sentences=len(I),clips=len(R),pairs={},regions={})
    for a,b in PAIRS:
        k=f'{a}|{b}'; J['pairs'][k]={m:dict(mean=float(np.nanmean([r[k][m] for r in R])),p10=float(np.nanpercentile([r[k][m] for r in R],10)),p90=float(np.nanpercentile([r[k][m] for r in R],90))) for m in('pitch','voicing','envelope','level','periodicity','hnr_frames')}
    for a in('rEO','rEM'): J['regions'][a]=dict(exchanged=float(np.mean([r[a]['exchanged'] for r in R])),same_outside=all(r[a]['same_outside'] for r in R),same_inside=all(r[a]['same_inside'] for r in R))
    by={}                                                             # the same by type of noise, means only
    for nz in('env','babble'):
        Q=[r for r in R if r['cond'].startswith(nz)]; by[nz]={f'{a}|{b}':{m:float(np.nanmean([r[f'{a}|{b}'][m] for r in Q])) for m in('pitch','voicing','envelope','level','periodicity')} for a,b in PAIRS}
    J['by noise']=by; json.dump(J,open(RT+'/results/intervention/selectivity.json','w'),indent=1) if STEP>0 else None
    for k,v in J['pairs'].items(): print(f'{k:10s}',' '.join(f"{m} {v[m]['mean']:6.2f}" for m in('pitch','voicing','envelope','level','periodicity')))
    print(J['regions'],'|',round(time.time()-T0),'s')
