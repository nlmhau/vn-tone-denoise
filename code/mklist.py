import sys,os,re,pandas as pd,numpy as np; W=sys.argv[1]
def fl(s): return pd.read_csv(f'{W}/fleurs/vi_vn/{s}.tsv',sep='\t',header=None,quoting=3,usecols=[0,1,3,6],names=['id','f','raw','txt','ch','n','g']).assign(s=s)
F=pd.concat([fl('dev'),fl('test')]); F=F[~F.txt.str.contains('[0-9]')]; F['path']=[f'fleurs/vi_vn/audio/{s}/{f}' for s,f in zip(F.s,F.f)]; F=F[[os.path.exists(W+'/'+p) for p in F.path]]
F=F.assign(key='F_'+F.s+'_'+F.f.str[:-4],spk='?',corpus='fleurs')
V=W+'/vivos/vivos/train'; g=dict(l.split()[:2] for l in open(V+'/genders.txt') if l.strip()); v=pd.DataFrame([l.rstrip('\n').split(' ',1) for l in open(V+'/prompts.txt') if l.strip()],columns=['f','txt'])
v['spk']=v.f.str.rsplit('_',n=1).str[0]; v['g']=v.spk.map(lambda s:'MALE' if g[s].lower().startswith('m') else 'FEMALE'); v['txt']=v.txt.str.lower(); v['path']=[f'vivos/vivos/train/waves/{s}/{f}.wav' for s,f in zip(v.spk,v.f)]
T=pd.read_csv(W+'/big/list.csv'); bad=set(T.txt); v=v[~v.txt.str.contains('[0-9]')&(v.txt.str.split().str.len()>=4)&~v.txt.isin(bad)]
v['k']=v.sample(frac=1,random_state=3).groupby('spk').cumcount(); v=v[v.k<110].assign(corpus='vivos',key=lambda d:'V_'+d.f,id=-1)
q=pd.concat([F,v])[['key','corpus','spk','g','id','txt','path']]; q.to_csv(W+'/t2/train.csv',index=False)
T.assign(key=['T_%d'%i for i in range(len(T))])[['key','corpus','spk','g','txt','path']].to_csv(W+'/t2/test.csv',index=False)
print(q.groupby('corpus').size().to_dict(),'overlap of FLEURS train texts with the 500:',F.txt.isin(bad).sum())
# development split and noise-augmentation flags (run once; needs the v1 training pickles to keep the v1 FLEURS split)
import glob,pickle,zlib
old=set()
for f in glob.glob(W+'/tone_[0-9].pkl'): old|={a[0] for a in pickle.load(open(f,'rb'))[0]}
q=pd.read_csv(W+'/t2/train.csv'); v=q[q.corpus=='vivos'].drop_duplicates('spk').sort_values('spk'); rng=np.random.default_rng(7)
dev=set(rng.choice(v[v.g=='FEMALE'].spk.values,3,replace=False))|set(rng.choice(v[v.g=='MALE'].spk.values,3,replace=False))
q['split']=np.where(q.corpus=='fleurs',np.where(q.id.isin(old),'train','dev'),np.where(q.spk.isin(dev),'dev','train')); q['aug']=[s=='dev' or zlib.crc32(k.encode())%3==0 for s,k in zip(q.split,q.key)]; q.to_csv(W+'/t2/train.csv',index=False)
