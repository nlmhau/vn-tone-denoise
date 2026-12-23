# score the frozen v2 tone classifiers ONCE on the 500 test sentences. usage: tscore.py W tagA tagB tagC   (tags as in t2/models/model_<tag>.pt)
import sys,json,numpy as np,pandas as pd,torch,torch.nn as nn; import tdata; from tcommon import TONES
W=sys.argv[1]; TAGS=sys.argv[2:5]; H=tdata.H; torch.set_num_threads(4)
class Net(nn.Module):
    def __init__(s,cin,w=64,drop=.2):
        super().__init__(); L=[];c=cin
        for k,dl in((5,1),(5,1),(5,2),(5,4),(3,1)): L+=[nn.Conv1d(c,w,k,padding=(k//2)*dl,dilation=dl),nn.BatchNorm1d(w),nn.ReLU(),nn.Dropout(drop)]; c=w
        s.f=nn.Sequential(*L); s.a=nn.Conv1d(w,1,1); s.o=nn.Sequential(nn.Linear(2*w+1,128),nn.ReLU(),nn.Dropout(drop),nn.Linear(128,6))
    def forward(s,x,dur):
        h=s.f(x); a=torch.softmax(s.a(h),-1); return s.o(torch.cat([(h*a).sum(-1),h[:,:,H],dur[:,None]],1))
def predict(tag,Z):
    m=torch.load(f'{W}/t2/models/model_{tag}.pt',map_location='cpu'); net=Net(m['cin'],m['width']); net.load_state_dict(m['state']); net.eval(); o=[]; var=m['var']
    with torch.no_grad():
        for i in range(0,len(Z['y']),2048):
            j=slice(i,i+2048); L=[]
            if var in 'AC': L.append(torch.from_numpy(Z['P'][j].astype('float32')))
            if var in 'BC': L.append(torch.from_numpy(Z['M'][j].astype('float32'))/3)
            L.append(torch.from_numpy(Z['X'][j].astype('float32'))); o.append(net(torch.cat(L,2).transpose(1,2),torch.from_numpy(Z['dur'][j])).argmax(1).numpy())
    return np.concatenate(o)
D=tdata.load(W,'test'); Z=tdata.windows(D); y=Z['y']; m=pd.DataFrame(Z['meta'],columns=['i','key','j']); k=m.key.str.split('_',expand=True); m['noise']=k[0]; m['snr']=k[1].astype(int); m['proc']=k[2]; m['ref']=y
m['corpus']=[D[i]['corpus'] for i in m.i]; m['spk']=[D[i]['spk'] for i in m.i]; NAMES=['A prosodic','B spectral','C both']; COLS=[]
for nm,tag in zip(NAMES,TAGS): m[nm]=predict(tag,Z); COLS.append(nm)
# ablation: v1 summary features + ExtraTrees, on the new boundaries and the new training speech
from sklearn.ensemble import ExtraTreesClassifier
TRD={k_:d for k_,d in tdata.load(W,'train').items() if d['split']=='train'}; Xt,yt,_=tdata.v1feats(TRD); Xs,ys,ms=tdata.v1feats(D); assert [(a,b,c) for a,b,c in ms]==list(Z['meta'])
et=ExtraTreesClassifier(500,min_samples_leaf=2,max_features=.3,class_weight='balanced_subsample',n_jobs=4,random_state=0).fit(Xt,yt); m['ET v1 features']=[TONES.index(t) for t in et.predict(Xs)]; COLS.append('ET v1 features')
print('sentences',m.i.nunique(),'scored syllables per clip set',int((m.proc=='clean').sum()),'| majority class share %',round(100*np.bincount(y[m.proc=='clean']).max()/(m.proc=='clean').sum(),1))
PR=['noisy','gtcrn','dpdfnet2','mix50']; mg=lambda a:np.where(a==4,3,a); out={}
for c in COLS:
    ok=(m[c]==m.ref); ok5=(mg(m[c].values)==mg(m.ref.values)); d=m.assign(ok=ok,ok5=ok5); print('\n==========',c)
    print('tone accuracy %'); print((100*d.pivot_table(index=['noise','snr'],columns='proc',values='ok')).reindex(columns=['clean']+PR).round(1).to_string())
    print('clean: 6 classes',round(100*d[d.proc=='clean'].ok.mean(),1),'| hoi+nga merged',round(100*d[d.proc=='clean'].ok5.mean(),1),'| by corpus',(100*d[d.proc=='clean'].groupby('corpus').ok.mean()).round(1).to_dict())
    N=d[d.noise!='none']
    def test(x,unit,t,col='ok'):
        U=np.sort(x[unit].unique()); B=np.random.default_rng(0).integers(len(U),size=(5000,len(U))); P={p:v.groupby(unit)[col].agg(['sum','size']).reindex(U).fillna(0).values for p,v in x.groupby('proc')}
        q=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); o=lambda z:100*z[:,0].sum()/z[:,1].sum(); s=[]
        for p in PR[1:]: e=q(P[p])-q(P['noisy']); s.append(f'{p} {o(P[p])-o(P["noisy"]):+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]')
        print(f'{t:28s} noisy {o(P["noisy"]):.1f} |',' | '.join(s))
    test(N,'i','H1 pooled, 500 sentences'); test(N,'i','H1 pooled, hoi+nga merged','ok5')
    for (nz,s_),x in N.groupby(['noise','snr']): test(x,'i',f'{nz} {s_} dB')
    for cp,x in N.groupby('corpus'): test(x,'i','corpus '+cp)
    test(N[N.corpus=='vivos'],'spk','VIVOS, speaker-level')
    r=d.assign(c=np.where(d.noise=='none','clean',d.noise+'_'+d.proc)); print('recall per tone %'); print((100*r.pivot_table(index='ref',columns='c',values='ok')).round(0).rename(index=dict(enumerate(TONES))).to_string())
m[['i','key','j','ref']+COLS].to_csv(W+'/t2/tone_v2_500_syllables.csv.gz',index=False)
g=m.assign(**{c:(m[c]==m.ref).astype(int) for c in COLS}).groupby(['i','corpus','spk','noise','snr','proc'])[COLS].sum().reset_index(); g['tone_n']=m.groupby(['i','corpus','spk','noise','snr','proc']).size().values; g.to_json(W+'/t2/tone_v2_500.jsonl',orient='records',lines=True,force_ascii=False); print('\nsaved',len(g),'clips')
