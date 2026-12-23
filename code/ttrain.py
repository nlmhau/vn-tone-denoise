# train one variant of the v2 tone classifier and score it on the development set. usage: ttrain.py W A|B|C tag epochs classweight(0/1) [width]
import sys,time,pickle,numpy as np,pandas as pd,torch,torch.nn as nn; import tdata; from tcommon import TONES
W,VAR,TAG,EP,CW=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); WID=int(sys.argv[6]) if len(sys.argv)>6 else 64; torch.manual_seed(0); np.random.seed(0); torch.set_num_threads(4); H=tdata.H
def inp(Z,idx):
    L=[]
    if VAR in 'AC': L.append(torch.from_numpy(Z['P'][idx].astype('float32')))
    if VAR in 'BC': L.append(torch.from_numpy(Z['M'][idx].astype('float32'))/3)
    L.append(torch.from_numpy(Z['X'][idx].astype('float32'))); return torch.cat(L,2).transpose(1,2),torch.from_numpy(Z['dur'][idx])
class Net(nn.Module):
    def __init__(s,cin,w=64,drop=.2):
        super().__init__(); L=[];c=cin
        for k,dl in((5,1),(5,1),(5,2),(5,4),(3,1)): L+=[nn.Conv1d(c,w,k,padding=(k//2)*dl,dilation=dl),nn.BatchNorm1d(w),nn.ReLU(),nn.Dropout(drop)]; c=w
        s.f=nn.Sequential(*L); s.a=nn.Conv1d(w,1,1); s.o=nn.Sequential(nn.Linear(2*w+1,128),nn.ReLU(),nn.Dropout(drop),nn.Linear(128,6))
    def forward(s,x,dur):
        h=s.f(x); a=torch.softmax(s.a(h),-1); return s.o(torch.cat([(h*a).sum(-1),h[:,:,H],dur[:,None]],1))
def predict(net,Z,bs=2048):
    net.eval(); o=[]
    with torch.no_grad():
        for i in range(0,len(Z['y']),bs): o.append(net(*inp(Z,np.arange(i,min(i+bs,len(Z['y']))))).argmax(1).numpy())
    return np.concatenate(o)
if __name__=='__main__':
    D=tdata.load(W,'train'); TR=tdata.windows({k:d for k,d in D.items() if d['split']=='train'}); DV=tdata.windows({k:d for k,d in D.items() if d['split']=='dev'}); n=len(TR['y'])
    cin=(5 if VAR in 'AC' else 0)+(40 if VAR in 'BC' else 0)+3; net=Net(cin,WID); print(VAR,TAG,'train syll',n,'dev syll',len(DV['y']),'params',sum(p.numel() for p in net.parameters()),flush=True)
    cw=torch.tensor(n/(6*np.bincount(TR['y'],minlength=6)),dtype=torch.float32)**.5 if CW else None; lossf=nn.CrossEntropyLoss(weight=cw,label_smoothing=.05)
    opt=torch.optim.AdamW(net.parameters(),2e-3,weight_decay=1e-2); BS=256; sched=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=EP*(n//BS)); t0=time.time()
    def report(tag):
        h=predict(net,DV); m=pd.DataFrame(DV['meta'],columns=['key','cond','j']); m['ok']=h==DV['y']; m['ref']=DV['y']; m['corpus']=[D[k]['corpus'] for k in m.key]
        a=m.groupby('cond').ok.mean().mul(100).round(1).to_dict(); print(tag,'dev acc',{k:a[k] for k in('clean','noisy','gtcrn','dpdfnet2')},'mean4',round(np.mean(list(a.values())),2),'| clean by corpus',m[m.cond=='clean'].groupby('corpus').ok.mean().mul(100).round(1).to_dict(),round(time.time()-t0),'s',flush=True); return m,h
    for ep in range(EP):
        net.train(); p=np.random.permutation(n)
        for i in range(0,n-BS+1,BS):
            idx=np.sort(p[i:i+BS]); x,du=inp(TR,idx)
            if VAR in 'AC': x[:,0]+=.1*torch.randn(len(idx),1)
            loss=lossf(net(x,du),torch.from_numpy(TR['y'][idx])); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        m,h=report(f'ep{ep+1}')
    print('recall per tone (dev)'); print((100*m.pivot_table(index='ref',columns='cond',values='ok')).round(0).rename(index=dict(enumerate(TONES))).to_string())
    c=m.cond=='clean'; print('confusion, clean dev (rows = reference)'); print((100*pd.crosstab(DV['y'][c],h[c],normalize='index')).round(0).astype(int).rename(index=dict(enumerate(TONES)),columns=dict(enumerate(TONES))).to_string())
    torch.save(dict(state=net.state_dict(),var=VAR,width=WID,cin=cin),f'{W}/t2/model_{VAR}_{TAG}.pt')
