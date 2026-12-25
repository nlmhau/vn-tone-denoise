# align_check.py <repo root> <folder with the audio parts part0.npz to part9.npz>: are the enhanced signals aligned in time with the noisy ones, and how much lower is the level of the speech in them?
# Lag: the shift, within +-50 ms, at which the cross-correlation of the enhanced with the noisy clip has its largest magnitude. Gain: the factor that fits the clean clip into the signal, by least squares, in dB relative to the same factor for the noisy clip.
# Exploratory answer to the review of 25 December 2026 (mixing signals that are not aligned would itself do harm). Writes results/intervention/alignment.json, about one minute on four cores.
import sys,os,json,statistics,collections
import numpy as np
from concurrent.futures import ProcessPoolExecutor
ROOT,AUDIO=sys.argv[1:3]; ENH=('gtcrn','dpdfnet2'); COND=('env_0','env_5','babble_0','babble_5'); MAXLAG=800          # samples at 16 kHz
def one(part):
    out=[]; bag=np.load(f'{AUDIO}/part{part}.npz',allow_pickle=False); items=sorted({k.split('|')[0] for k in bag.files},key=int)
    for i in items:
        clean=bag[f'{i}|none_99_clean'].astype(np.float64)
        for c in COND:
            noisy=bag[f'{i}|{c}_noisy'].astype(np.float64); n=len(noisy); size=1<<int(np.ceil(np.log2(2*n))); fn=np.fft.rfft(noisy,size); g0=float(clean[:n]@noisy)/float(clean[:n]@clean[:n])
            for e in ENH:
                x=bag[f'{i}|{c}_{e}'].astype(np.float64)[:n]; r=np.fft.irfft(np.fft.rfft(x,size)*np.conj(fn),size); r=np.concatenate([r[-MAXLAG:],r[:MAXLAG+1]]); g=float(clean[:len(x)]@x)/float(clean[:n]@clean[:n])
                out.append((int(i),c,e,int(np.argmax(np.abs(r)))-MAXLAG,20*float(np.log10(abs(g/g0))),len(x)-n))
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool: rows=[r for part in pool.map(one,range(10)) for r in part]
    res={}
    for e in ENH:
        q=[r for r in rows if r[2]==e]; lag=collections.Counter(r[3] for r in q)
        res[e]=dict(clips=len(q),lag_zero=lag[0],other_lags={f'{r[0]}|{r[1]}':r[3] for r in q if r[3]},median_gain_db=round(statistics.median(r[4] for r in q),2),clips_of_other_length=sum(r[5]!=0 for r in q)); print(e,res[e])
    json.dump(res,open(ROOT+'/results/intervention/alignment.json','w'),indent=1)
