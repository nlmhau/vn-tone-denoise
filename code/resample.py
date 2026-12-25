# The bootstrap used for every interval on the 500 sentences: a matrix (resamples x sentences) that says how often each sentence is drawn.
# Unit drawn (docs/protocol_intervention.md, common rules): the speaker for VIVOS (19) and the sentence for FLEURS (150, no speaker identity), within each corpus, 5,000 resamples, seed 0. All signals and noise conditions of a sentence stay together.
# VT_UNIT=sentence gives the bootstrap over sentences under which the earlier tests were registered; code/unit_compare.py lists every verdict that depends on the choice.
import os,numpy as np,pandas as pd
def weights(root,B=5000,unit=None):
    unit=unit or os.environ.get('VT_UNIT','speaker'); q=pd.read_csv(root+'/results/list_500.csv'); n=len(q); g=np.random.default_rng(0)
    if unit=='sentence': d=g.integers(n,size=(B,n)); return np.stack([np.bincount(r,None,n) for r in d]).astype(float)
    assert unit=='speaker'; viv=(q.corpus=='vivos').values; name=np.where(viv,q.spk.astype(str),['F%03d'%i for i in range(n)]); a,b=sorted(set(name[viv])),sorted(set(name[~viv])); pos={u:k for k,u in enumerate(a+b)}
    M=np.concatenate([g.multinomial(len(u),np.full(len(u),1/len(u)),size=B) for u in(a,b)],1).astype(float); return M[:,[pos[u] for u in name]]
