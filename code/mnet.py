# the v2 classifier network with a free number of output classes (same layers as code/tnet.py)
import torch,torch.nn as nn; H=40
class Net(nn.Module):
    def __init__(s,cin,w=128,classes=6,drop=.2):
        super().__init__(); L=[];c=cin
        for k,dl in((5,1),(5,1),(5,2),(5,4),(3,1)): L+=[nn.Conv1d(c,w,k,padding=(k//2)*dl,dilation=dl),nn.BatchNorm1d(w),nn.ReLU(),nn.Dropout(drop)]; c=w
        s.f=nn.Sequential(*L); s.a=nn.Conv1d(w,1,1); s.o=nn.Sequential(nn.Linear(2*w+1,128),nn.ReLU(),nn.Dropout(drop),nn.Linear(128,classes))
    def forward(s,x,dur):
        h=s.f(x); a=torch.softmax(s.a(h),-1); return s.o(torch.cat([(h*a).sum(-1),h[:,:,H],dur[:,None]],1))
