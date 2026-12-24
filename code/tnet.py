# frozen v2 tone classifier: network and prediction (same definition as in tscore.py and kaggle/tonecnn.py)
import numpy as np,torch,torch.nn as nn; import tdata; H=tdata.H
class Net(nn.Module):
    def __init__(s,cin,w=64,drop=.2):
        super().__init__(); L=[];c=cin
        for k,dl in((5,1),(5,1),(5,2),(5,4),(3,1)): L+=[nn.Conv1d(c,w,k,padding=(k//2)*dl,dilation=dl),nn.BatchNorm1d(w),nn.ReLU(),nn.Dropout(drop)]; c=w
        s.f=nn.Sequential(*L); s.a=nn.Conv1d(w,1,1); s.o=nn.Sequential(nn.Linear(2*w+1,128),nn.ReLU(),nn.Dropout(drop),nn.Linear(128,6))
    def forward(s,x,dur):
        h=s.f(x); a=torch.softmax(s.a(h),-1); return s.o(torch.cat([(h*a).sum(-1),h[:,:,H],dur[:,None]],1))
def predict(path,Z):
    m=torch.load(path,map_location='cpu'); net=Net(m['cin'],m['width']); net.load_state_dict(m['state']); net.eval(); o=[]; var=m['var']
    with torch.no_grad():
        for i in range(0,len(Z['y']),2048):
            j=slice(i,i+2048); L=[]
            if var in 'AC': L.append(torch.from_numpy(Z['P'][j].astype('float32')))
            if var in 'BC': L.append(torch.from_numpy(Z['M'][j].astype('float32'))/3)
            L.append(torch.from_numpy(Z['X'][j].astype('float32'))); o.append(net(torch.cat(L,2).transpose(1,2),torch.from_numpy(Z['dur'][j])).argmax(1).numpy())
    return np.concatenate(o)
