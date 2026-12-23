# CTC forced alignment of the reference text on CLEAN audio. usage: ctcalign.py W list.csv out.pkl shard nsh ; list has columns key,path,txt
import sys,os,re,json,time,pickle,unicodedata as u,numpy as np,pandas as pd,torch,soundfile as sf
from math import gcd; from scipy.signal import resample_poly
W,LST,OUT,sh,ns=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); torch.set_num_threads(1); SR=16000
from transformers import Wav2Vec2Config,Wav2Vec2ForCTC
M=W+'/models/w2v'; net=Wav2Vec2ForCTC(Wav2Vec2Config.from_pretrained(M)); sd=torch.load(M+'/pytorch_model.bin',map_location='cpu',weights_only=True)
miss=net.load_state_dict(sd,strict=False); assert not [k for k in miss.missing_keys if 'masked' not in k and 'parametrizations' not in k],miss.missing_keys[:5]
if any('parametrizations' in k for k in miss.missing_keys): # old weight-norm names
    ren={k.replace('conv.weight_g','conv.parametrizations.weight.original0').replace('conv.weight_v','conv.parametrizations.weight.original1'):v for k,v in sd.items()}; miss=net.load_state_dict(ren,strict=False); assert not [k for k in miss.missing_keys if 'masked' not in k],miss.missing_keys[:5]
net.eval(); V=json.load(open(M+'/vocab.json')); BL=V['<pad>']
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
def load(p):
    x,sr=sf.read(p,dtype='float32'); x=x.mean(1) if x.ndim>1 else x
    if sr!=SR: g=gcd(sr,SR); x=resample_poly(x,SR//g,sr//g)
    return x.astype('float32')
def viterbi(lp,ids):
    L=len(ids); S=2*L+1; ext=np.full(S,BL); ext[1::2]=ids; T=len(lp); E=lp[:,ext]; NI=-1e9
    skip=np.zeros(S,bool); skip[3::2]=ext[3::2]!=ext[1:-2:2]
    d=np.full(S,NI); d[0]=E[0,0]; d[1]=E[0,1]; bp=np.zeros((T,S),'int8')
    for t in range(1,T):
        a=d; b=np.r_[NI,d[:-1]]; c=np.where(skip,np.r_[NI,NI,d[:-2]],NI); q=np.stack([a,b,c]); k=q.argmax(0); bp[t]=k; d=q[k,np.arange(S)]+E[t]
    s=S-1 if d[S-1]>=d[S-2] else S-2; score=d[s]; path=np.zeros(T,int)
    for t in range(T-1,-1,-1): path[t]=s; s-=int(bp[t,s])
    return path,score/T
out={}; q=pd.read_csv(LST); t0=time.time()
for n,r in enumerate(q.itertuples()):
    if n%ns!=sh: continue
    ws=cl(r.txt).split(); 
    if not ws or any(c not in V for w in ws for c in w): continue
    x=load(r.path if os.path.isabs(r.path) else os.path.join(W,r.path)); x=(x-x.mean())/np.sqrt(x.var()+1e-7)
    with torch.no_grad(): lp=torch.log_softmax(net(torch.from_numpy(x)[None]).logits[0],-1).numpy()
    ids=[];own=[]
    for k,w in enumerate(ws):
        if k: ids.append(V['|']); own.append(-1)
        for j,c in enumerate(w): ids.append(V[c]); own.append((k,j))
    if len(lp)<len(ids)+2: continue
    path,sc=viterbi(lp,ids); f=len(x)/SR/len(lp); A=[[] for _ in ws]
    for m,o in enumerate(own):
        z=np.flatnonzero(path==2*m+1)
        if o!=-1: A[o[0]].append((z[0]*f,(z[-1]+1)*f,float(lp[z,ids[m]].max())))
    out[r.key]=dict(words=ws,al=A,score=float(sc),dur=len(x)/SR)
pickle.dump(out,open(f'{OUT}.{sh}','wb')); print('done',sh,len(out),round(time.time()-t0),'s')
