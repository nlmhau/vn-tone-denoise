# Part T5b of docs/protocol_intervention.md: local SNR of the stretches that part A exchanges, for every word of the 500 sentences and every noise condition.
# usage: local_snr.py <work dir with kg/audio/part*.npz> <repo root>      -> results/intervention/local_snr.csv.gz (i, word, noise, snr, onset_ms, snr_onset, snr_middle; dB; words with boundaries only)
# The mixtures were made as noisy = (clean + noise * gain) / max(1, peak) (prep5.py). The speech inside a mixture is therefore the clean recording times c, with c = 1 unless the mixture had to be scaled down;
# then c is the least-squares fit of the clean recording to the mixture. Noise = mixture - c * clean. Local SNR = energy of the speech over energy of the noise inside the stretch.
# Stretches as in ivlib.region_masks(): onset = start of the syllable to start of the rhyme; middle = a stretch of the same length in the middle of the rhyme (shorter if the rhyme is shorter).
import sys,json,glob,zipfile,numpy as np,pandas as pd
WK,RT=sys.argv[1:3]; SR=16000; RG=json.load(open(RT+'/results/intervention/regions_500.json')); CO=[(a,b) for a in('env','babble') for b in(0,5)]; f=lambda t:int(round(t*SR/1000)); out=[]; sc=[]
for p in sorted(glob.glob(WK+'/kg/audio/part*.npz')):
    z=np.load(p); I=sorted({int(q.split('|')[0]) for q in zipfile.ZipFile(p).namelist()})
    for i in I:
        x=z[f'{i}|none_99_clean'].astype('float64')/32767
        for nz,sn in CO:
            y=z[f'{i}|{nz}_{sn}_noisy'].astype('float64')/32767; assert len(y)==len(x); c=1. if np.abs(y).max()<32766/32767 else min(1.,float(y@x)/float(x@x)); s=c*x; n=y-s; sc.append(c); db=lambda a,b:10*np.log10(max(float((s[a:b]**2).sum()),1e-12)/max(float((n[a:b]**2).sum()),1e-12))
            for j,(w,a,r,e) in enumerate(RG[str(i)]):
                if a is None: continue
                d=min(f(r)-f(a),f(e)-f(r)); m=(f(r)+f(e))//2
                if d<=0: continue
                out.append((i,j,nz,sn,r-a,round(db(f(a),f(r)),2),round(db(m-d//2,m-d//2+d),2)))
d=pd.DataFrame(out,columns=['i','word','noise','snr','onset_ms','snr_onset','snr_middle']).sort_values(['i','word','noise','snr']); d.to_csv(RT+'/results/intervention/local_snr.csv.gz',index=False,compression=dict(method='gzip',mtime=0)); sc=np.array(sc)
print('rows',len(d),'| sentences',d.i.nunique(),'| mixtures scaled down',int((sc<1).sum()),'of',len(sc),'smallest factor %.3f'%sc.min()); print(d.groupby(['noise','snr'])[['snr_onset','snr_middle']].mean().round(2)); print('medians',d.snr_onset.median(),d.snr_middle.median(),'| onset below middle in %.1f%% of the words'%(100*(d.snr_onset<d.snr_middle).mean()))
