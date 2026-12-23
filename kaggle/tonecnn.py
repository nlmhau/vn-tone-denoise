# Kaggle GPU run: train the v2 tone classifiers (variants A, B, C) and score them on the DEVELOPMENT set only. The 500 test sentences are not here.
import json,time,glob,numpy as np,torch,torch.nn as nn
I=glob.glob('/kaggle/input/**/frames.npz',recursive=True)[0]; Z=np.load(I); meta=json.load(open(I.replace('frames.npz','meta.json'))); dev='cuda' if torch.cuda.is_available() else 'cpu'; print('device',dev,torch.cuda.get_device_name(0) if dev=='cuda' else '',flush=True)
P,M,idx,syl=Z['P'],Z['M'],Z['idx'],Z['syl']; utt=meta['utt']; H=40; PADP=np.array([0,0,0,-3,-1],'float16'); S={}
for u,a,b,t in syl: S.setdefault(int(u),[]).append((a,b,int(t)))
def windows(split):
    XP=[];XM=[];XX=[];Y=[];DU=[];me=[]
    for u,c,off,n in idx:
        if utt[u][1]!=split or u not in S: continue
        p=P[off:off+n]; m=M[off:off+n]; Pp=np.concatenate([np.tile(PADP,(H,1)),p,np.tile(PADP,(H,1))]); Mp=np.pad(m,((H,H),(0,0))); tt=(np.arange(-H,n+H)+.5)/100; oth=np.zeros(n+2*H,bool); val=(tt>0)&(tt<n/100)
        for a,b,_ in S[u]: oth|=(tt>=a)&(tt<=b)
        for j,(a,b,t) in enumerate(S[u]):
            ce=min(max(int(round((a+b)/2*100)),0),n-1); sl=slice(ce,ce+2*H+1); ins=(tt[sl]>=a)&(tt[sl]<=b)
            XP.append(Pp[sl]); XM.append(Mp[sl]); XX.append(np.c_[ins,oth[sl]&~ins,val[sl]]); Y.append(t); DU.append(b-a); me.append((int(u),int(c),j))
    return dict(P=torch.from_numpy(np.stack(XP)).to(dev),M=torch.from_numpy(np.stack(XM)).to(dev),X=torch.from_numpy(np.stack(XX).astype('float16')).to(dev),y=torch.tensor(Y).to(dev),dur=torch.tensor(DU,dtype=torch.float32).to(dev),meta=np.array(me))
t0=time.time(); TR=windows('train'); DV=windows('dev'); n=len(TR['y']); print('train syll',n,'dev syll',len(DV['y']),'build s',round(time.time()-t0),flush=True)
def inp(Zs,i,var):
    L=[]
    if var in 'AC': L.append(Zs['P'][i].float())
    if var in 'BC': L.append(Zs['M'][i].float()/3)
    L.append(Zs['X'][i].float()); return torch.cat(L,2).transpose(1,2),Zs['dur'][i]
class Net(nn.Module):
    def __init__(s,cin,w=64,drop=.2):
        super().__init__(); L=[];c=cin
        for k,dl in((5,1),(5,1),(5,2),(5,4),(3,1)): L+=[nn.Conv1d(c,w,k,padding=(k//2)*dl,dilation=dl),nn.BatchNorm1d(w),nn.ReLU(),nn.Dropout(drop)]; c=w
        s.f=nn.Sequential(*L); s.a=nn.Conv1d(w,1,1); s.o=nn.Sequential(nn.Linear(2*w+1,128),nn.ReLU(),nn.Dropout(drop),nn.Linear(128,6))
    def forward(s,x,dur):
        h=s.f(x); a=torch.softmax(s.a(h),-1); return s.o(torch.cat([(h*a).sum(-1),h[:,:,H],dur[:,None]],1))
def predict(net,Zs,var):
    net.eval(); o=[]
    with torch.no_grad():
        for i in range(0,len(Zs['y']),4096): o.append(net(*inp(Zs,torch.arange(i,min(i+4096,len(Zs['y'])),device=dev),var)).argmax(1))
    return torch.cat(o).cpu().numpy()
dm=DV['meta']; dy=DV['y'].cpu().numpy(); corp=np.array([utt[u][2] for u in dm[:,0]]); LOG=[]; EP=15; BS=256
def score(h):
    ok=h==dy; a={meta['conds'][c]:float(100*ok[dm[:,1]==c].mean()) for c in range(4)}; a['mean4']=float(np.mean(list(a.values()))); a['clean_vivos']=float(100*ok[(dm[:,1]==0)&(corp=='vivos')].mean()); a['clean_fleurs']=float(100*ok[(dm[:,1]==0)&(corp=='fleurs')].mean())
    a['recall_clean']=[float(100*ok[(dm[:,1]==0)&(dy==t)].mean()) for t in range(6)]; a['macro_recall_clean']=float(np.mean(a['recall_clean'])); return a
for var in 'ABC':
    for cw in (0,1):
        for wid in (64,128):
            torch.manual_seed(0); np.random.seed(0); cin=(5 if var in 'AC' else 0)+(40 if var in 'BC' else 0)+3; net=Net(cin,wid).to(dev); t0=time.time()
            w=(n/(6*torch.bincount(TR['y'],minlength=6).float()))**.5 if cw else None; lossf=nn.CrossEntropyLoss(weight=w,label_smoothing=.05); opt=torch.optim.AdamW(net.parameters(),2e-3,weight_decay=1e-2); sched=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=EP*(n//BS))
            for ep in range(EP):
                net.train(); p=torch.randperm(n,device=dev)
                for i in range(0,n-BS+1,BS):
                    j=p[i:i+BS]; x,du=inp(TR,j,var)
                    if var in 'AC': x[:,0]+=.1*torch.randn(len(j),1,device=dev)
                    loss=lossf(net(x,du),TR['y'][j]); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
            h=predict(net,DV,var); a=score(h); tag=f'{var}_cw{cw}_w{wid}'; a.update(tag=tag,var=var,cw=cw,width=wid,cin=cin,seconds=round(time.time()-t0)); LOG.append(a)
            print(tag,'mean4',round(a['mean4'],2),{k:round(a[k],1) for k in('clean','noisy','gtcrn','dpdfnet2','clean_vivos','clean_fleurs','macro_recall_clean')},a['seconds'],'s',flush=True)
            torch.save(dict(state={k:v.cpu() for k,v in net.state_dict().items()},var=var,width=wid,cin=cin,cw=cw),f'/kaggle/working/model_{tag}.pt'); np.save(f'/kaggle/working/devpred_{tag}.npy',h.astype('int8'))
json.dump(LOG,open('/kaggle/working/dev_log.json','w')); np.save('/kaggle/working/dev_meta.npy',np.c_[dm,dy]); print('done')
