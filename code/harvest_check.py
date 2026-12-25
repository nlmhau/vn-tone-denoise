# cross-check of part C (docs/protocol_intervention.md) with a third pitch tracker, WORLD Harvest, with its own bookkeeping; every 10th test sentence, about two minutes on four cores
# usage: harvest_check.py <repo root> <folder with part*.npz> <meta.json with syllable times>   -> results/intervention/harvest_check.json
import sys,json,zipfile,glob,numpy as np,pyworld as pw; from concurrent.futures import ProcessPoolExecutor as PX
R,F,M=sys.argv[1:4]; ME=json.load(open(M)); WI={}
for f in sorted(glob.glob(F+'/part*.npz')):
    for q in zipfile.ZipFile(f).namelist(): WI.setdefault(int(q.split('|')[0]),f)
def one(i):
    z=np.load(WI[i]); lo,hi=(65,350) if ME['g'][i]=='MALE' else (100,500); hv=lambda k:pw.harvest(z[k].astype('float64')/32767,16000,f0_floor=lo,f0_ceil=hi,frame_period=10.)[0]; c=hv(f'{i}|none_99_clean'); t=np.arange(len(c))*.01; ins=np.zeros(len(c),bool)
    for a,b,_ in ME['syl'].get(str(i),[]): ins|=(t>=float(a))&(t<=float(b))
    v=ins&(c>0); o={}
    for cd in('env_0','env_5','babble_0','babble_5'):
        for p in('noisy','gtcrn','dpdfnet2','mix50'):
            f=hv(f'{i}|{cd}_{p}')[:len(c)]; d=np.abs(1200*np.log2(np.maximum(f,1)/np.maximum(c[:len(f)],1))); k=v[:len(f)]; o[cd,p]=(int((k&(f>0)&(d<=50)).sum()),int(k.sum()),int((k&(f>0)).sum()))
    return o
if __name__=='__main__':
    I=[i for i in sorted(WI) if i%10==3]; T={}
    with PX(4) as ex:
        for o in ex.map(one,I):
            for (cd,p),x in o.items(): T[p]=np.add(T.get(p,(0,0,0)),x)
    out=dict(sentences=len(I),tracker='WORLD Harvest',within_50_cents_pct={p:round(100*float(x[0])/float(x[1]),1) for p,x in T.items()},within_50_cents_of_the_frames_voiced_in_both_pct={p:round(100*float(x[0])/float(x[2]),1) for p,x in T.items()}); json.dump(out,open(R+'/results/intervention/harvest_check.json','w'),indent=0); print(out)
