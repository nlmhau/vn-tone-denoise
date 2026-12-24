# build the single-file Kaggle script of amendment 3 in docs/protocol_mechanism.md. usage: kbuild_joint.py <work dir> <repo root> <folder with the classifiers of the mechanism test>
# needs kg/score/meta.json, t2/train.csv and t2/al_train.pkl.* (own files written by mklist.py and ctcalign.py)
import sys,os,json,glob,pickle,lzma,base64,hashlib,pandas as pd,numpy as np; W,R,NAT=sys.argv[1:4]; sys.path.insert(0,R+'/code'); import tcommon as c
h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; Z=W+'/models/sherpa-onnx-zipformer-vi-int8-2025-04-20/'; rd=lambda p:open(p,encoding='utf-8').read()
SHA={**{f'model_{v}_cw0_w128.pt':h16(f'{R}/models/tone_v2/model_{v}_cw0_w128.pt') for v in 'ABC'},**{n:h16(Z+n) for n in('encoder-epoch-12-avg-8.int8.onnx','decoder-epoch-12-avg-8.onnx','joiner-epoch-12-avg-8.int8.onnx','tokens.txt')},'dpdfnet2.onnx':h16(W+'/models/dpdfnet2.onnx'),'tone_B_nat':h16(sorted(glob.glob(NAT+'/**/*tone_B_nat*.pt',recursive=True))[0])}
q=pd.read_csv(W+'/t2/train.csv'); q=q[(q.corpus=='vivos')|q.key.str.startswith('F_test_')]; test=set(pd.read_csv(R+'/results/list_500.csv').txt); assert not q.txt.isin(test).any()          # FLEURS recordings of the part "dev" are the test babble and stay out
d=q[q.split=='dev']; d=pd.concat([d[d.corpus=='vivos'].sample(180,random_state=0),d[d.corpus=='fleurs'].sample(60,random_state=0)]); q=pd.concat([q[q.split=='train'],d]); AL={}
for f in glob.glob(W+'/t2/al_train.pkl.*'): AL.update(pickle.load(open(f,'rb')))
def enc(y):
    o=[];p=0
    for a,b,t in y: a=round(float(a)*1000); b=round(float(b)*1000); o+=[a-p,b-a,c.TONES.index(t)]; p=b
    return o
pk=lambda b:base64.b85encode(lzma.compress(b,preset=9|lzma.PRESET_EXTREME)).decode()
T=[[r.key,r.txt.strip(),int(r.split=='dev'),enc(c.syllables(AL[r.key])) if r.key in AL else []] for r in q.itertuples()]
for r in q.itertuples(): k=r.key; assert r.path==(f'vivos/vivos/train/waves/{k[2:].rsplit("_",1)[0]}/{k[2:]}.wav' if k[0]=='V' else f'fleurs/vi_vn/audio/test/{k[7:]}.wav'),r
x=pd.read_csv(W+'/fleurs/vi_vn/train.tsv',sep='\t',header=None,quoting=3,usecols=[1,3,5],names=['f','txt','n']); x=x[~x.txt.str.contains('[0-9]')&~x.txt.isin(test)&(x.n<=20*16000)]; T+=[['F_train_'+f[:-4],t.strip(),0,[]] for f,t in zip(x.f,x.txt)]          # amendment 6: training part of FLEURS, without syllable boundaries
print('added sentences',len(x),x.txt.nunique(),'hours',round(x.n.sum()/16000/3600,2)); B=pk(json.dumps(T,ensure_ascii=False,separators=(',',':')).encode()); print('sentences',len(T),{s:sum(t[2]==s for t in T) for s in(0,1)},'without alignment',sum(not t[3] for t in T),'syllables',sum(len(t[3])//3 for t in T),'list KB',len(B)//1024)
os.makedirs(W+'/kg/joint',exist_ok=True); f=W+'/kg/joint/joint.py'; open(f,'w',encoding='utf-8').write('FILES='+repr({n:rd(f'{R}/code/{n}') for n in('tcommon.py','tdata.py','mnet.py')})+'\nMETA='+repr(pk(rd(W+'/kg/score/meta.json').encode()))+'\nTRAIN='+repr(B)+'\nSHA='+repr(SHA)+'\n'+rd(R+'/kaggle/joint_body.py')); compile(rd(f),f,'exec'); print(f,os.path.getsize(f)//1024,'KB')
