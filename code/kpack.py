# pack per-utterance frame features into portable arrays for the Kaggle training run (no pickles: numpy versions differ)
import sys,json,numpy as np; import tdata; from tcommon import TONES
W=sys.argv[1]; D=tdata.load(W,'train'); P=[];M=[];idx=[];syl=[];utt=[];off=0; CO=['clean','noisy','gtcrn','dpdfnet2']
for u,(k,d) in enumerate(D.items()):
    utt.append((k,d['split'],d['corpus'],d['spk'],d.get('noise',('none',99))[0],int(d.get('noise',('none',99))[1])))
    for a,b,t in d['syl']: syl.append((u,a,b,TONES.index(t)))
    for c,(p,m) in d['cond'].items(): P.append(p); M.append(m); idx.append((u,CO.index(c),off,len(p))); off+=len(p)
np.savez(W+'/kg/tonefeat/frames.npz',P=np.concatenate(P),M=np.concatenate(M),idx=np.array(idx,'int64'),syl=np.array(syl,'float64'))
json.dump(dict(utt=utt,conds=CO,tones=TONES),open(W+'/kg/tonefeat/meta.json','w'),ensure_ascii=False); print('utts',len(utt),'clips',len(idx),'frames',off,'syllables',len(syl),'train/dev utts',sum(x[1]=='train' for x in utt),sum(x[1]=='dev' for x in utt))
