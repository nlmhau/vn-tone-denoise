# shared by the Kaggle scripts: CTC forced alignment of a known text on one clip (same algorithm as code/ctcalign.py)
import json,re,unicodedata as u,numpy as np,torch
W2V='nguyenvulebinh/wav2vec2-base-vietnamese-250h'; W2V_REV='69e9000591623e5a4fc2f502407860bcdc0de0b2'
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
def w2v_load(dev,local=''):
    from transformers import Wav2Vec2Config,Wav2Vec2ForCTC
    N=('config.json','pytorch_model.bin','vocab.json')
    if local: F={f:f'{local}/{f}' for f in N}
    else:
        from huggingface_hub import hf_hub_download as h; F={f:h(W2V,f,revision=W2V_REV) for f in N}
    net=Wav2Vec2ForCTC(Wav2Vec2Config.from_pretrained(F['config.json'])); sd=torch.load(F['pytorch_model.bin'],map_location='cpu',weights_only=True)
    miss=net.load_state_dict(sd,strict=False); assert not [k for k in miss.missing_keys if 'masked' not in k and 'parametrizations' not in k],miss.missing_keys[:5]
    if any('parametrizations' in k for k in miss.missing_keys): # old weight-norm names
        ren={k.replace('conv.weight_g','conv.parametrizations.weight.original0').replace('conv.weight_v','conv.parametrizations.weight.original1'):v for k,v in sd.items()}; miss=net.load_state_dict(ren,strict=False); assert not [k for k in miss.missing_keys if 'masked' not in k],miss.missing_keys[:5]
    return net.eval().to(dev),json.load(open(F['vocab.json']))
def viterbi(lp,ids,BL):
    L=len(ids); S=2*L+1; ext=np.full(S,BL); ext[1::2]=ids; T=len(lp); E=lp[:,ext]; NI=-1e9
    skip=np.zeros(S,bool); skip[3::2]=ext[3::2]!=ext[1:-2:2]
    d=np.full(S,NI); d[0]=E[0,0]; d[1]=E[0,1]; bp=np.zeros((T,S),'int8')
    for t in range(1,T):
        a=d; b=np.r_[NI,d[:-1]]; c=np.where(skip,np.r_[NI,NI,d[:-2]],NI); q=np.stack([a,b,c]); k=q.argmax(0); bp[t]=k; d=q[k,np.arange(S)]+E[t]
    s=S-1 if d[S-1]>=d[S-2] else S-2; score=d[s]; path=np.zeros(T,int)
    for t in range(T-1,-1,-1): path[t]=s; s-=int(bp[t,s])
    return path,score/T
def ctc_align(net,V,x,txt,dev):
    # x: float waveform at 16 kHz. returns {'al': per word, per character [start s, end s, max log prob], 'score'} or None
    ws=cl(txt).split()
    if not ws or any(c not in V for w in ws for c in w): return None
    x=x.astype('float32'); x=(x-x.mean())/np.sqrt(x.var()+1e-7)
    with torch.no_grad(): lp=torch.log_softmax(net(torch.from_numpy(x)[None].to(dev)).logits[0].float(),-1).cpu().numpy()
    ids=[];own=[]
    for k,w in enumerate(ws):
        if k: ids.append(V['|']); own.append(-1)
        for j,c in enumerate(w): ids.append(V[c]); own.append((k,j))
    if len(lp)<len(ids)+2: return None
    path,sc=viterbi(lp,ids,V['<pad>']); f=len(x)/16000/len(lp); A=[[] for _ in ws]
    for m,o in enumerate(own):
        z=np.flatnonzero(path==2*m+1)
        if o!=-1: A[o[0]].append([float(z[0]*f),float((z[-1]+1)*f),float(lp[z,ids[m]].max())])
    return dict(al=A,score=float(sc))
