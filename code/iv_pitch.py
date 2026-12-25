# part C of docs/protocol_intervention.md: compares the pitch tracks of the processed signals with the tracks of the clean recordings.
# usage: iv_pitch.py <repo root> <unseen_tracks.npz> <meta.json with syllable times>   -> results/intervention/pitch_counts.csv.gz (counts per sentence, condition, signal and tracker; statistics in iv_ana.py)
# Grid: the 20 ms steps of CREPE; Praat is read 5 ms later (its frames lie at 5, 15, 25 ms ...), for the clean and the processed signal alike.
import sys,json,numpy as np,pandas as pd; R,F,M=sys.argv[1:4]; z=np.load(F,allow_pickle=False); ME=json.load(open(M)); K=set(z.files); st=lambda a,b:12*np.log2(np.maximum(a,1e-3)/np.maximum(b,1e-3)); rows=[]
def contour(x,y,t,ref,S):
    """sum of the correlations between two log-pitch contours over the syllables with at least four reference frames and a moving clean contour, and the number of these syllables"""
    r=[]
    for a,b in S:
        k=ref&(t>=a)&(t<=b)
        if k.sum()>=4:
            p,q=np.log2(x[k]),np.log2(np.maximum(y[k],1)); s,v=p.std(),q.std()
            if s>.01: r.append(float(((p-p.mean())*(q-q.mean())).mean()/(s*v)) if v>1e-6 else 0.)
    return sum(r),len(r)
C=sorted({k.rsplit('|',1)[0] for k in K}); S_=sorted({int(k.split('|')[0]) for k in C})
for i in S_:
    base=f'{i}|none_99_clean'; syl=ME['syl'].get(str(i))
    if not syl or base+'|f' not in K or base+'|cf' not in K: continue
    S=[(float(a),float(b)) for a,b,_ in syl]; pf,ph=z[base+'|f'].astype('float64'),z[base+'|h'].astype('float64'); cf=z[base+'|cf'].astype('float64'); n=min(len(cf),len(pf)//2); P=np.arange(n)*2; cf=cf[:n]; pf,ph=pf[P],ph[P]; t=.02*np.arange(n); ins=np.zeros(n,bool)
    for a,b in S: ins|=(t>=a)&(t<=b)
    vo=ins&(pf>0); ref=vo&(np.abs(st(pf,cf))<=.5)
    for k in[c for c in C if c.startswith(f'{i}|') and c!=base]:
        nz,sn,p=k.split('|')[1].split('_'); 
        if k+'|cf' in K:
            y=z[k+'|cf'].astype('float64')[:n]; d=np.abs(st(y,cf)); r,m=contour(cf,y,t,ref,S); rows.append(dict(key=i,noise=nz,snr=int(sn),proc=p,tracker='crepe',ref=int(ref.sum()),hit50=int((ref&(d<=.5)).sum()),hit100=int((ref&(d<=1)).sum()),octave=int((ref&(d>6)).sum()),contour_r=r,contours=m))
        if k+'|u' in K:
            v,y,h=[z[k+'|'+q].astype('float64')[P] for q in 'fuh']; d=np.abs(st(y,pf)); r,m=contour(pf,y,t,ref,S); w=v>0; both=vo&w
            rows.append(dict(key=i,noise=nz,snr=int(sn),proc=p,tracker='praat',ref=int(ref.sum()),hit50=int((ref&(d<=.5)).sum()),hit100=int((ref&(d<=1)).sum()),octave=int((ref&(d>6)).sum()),contour_r=r,contours=m,frames=int(ins.sum()),verr=int((ins&(w!=(pf>0))).sum()),miss=int((vo&~w).sum()),false=int((ins&(pf<=0)&w).sum()),voiced=int(vo.sum()),both=int(both.sum()),gross=int((both&(np.abs(v/np.maximum(pf,1)-1)>.2)).sum()),hnr_abs=float(np.abs(h-ph)[vo].sum()),hnr_diff=float((h-ph)[vo].sum())))
d=pd.DataFrame(rows); d.to_csv(R+'/results/intervention/pitch_counts.csv.gz',index=False,compression=dict(method='gzip',mtime=0)); print(len(d),'rows |',d.key.nunique(),'sentences | reference frames',int(d[(d.proc=='noisy')&(d.tracker=='crepe')].ref.sum()))
