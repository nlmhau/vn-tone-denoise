# build the single-file Kaggle scripts. usage: kbuild.py <work dir> <repo root>   (hc500b also needs <work dir>/kg/score/meta.json and the frozen models, see below)
import sys,os,json,pandas as pd; W,R=sys.argv[1:3]; K=R+'/kaggle/'
T=pd.read_csv(R+'/results/list_500.csv').txt.tolist(); assert len(T)==500; TX='TEXTS='+repr(json.dumps(T,ensure_ascii=False))+'\n'; ka=open(K+'kalign.py',encoding='utf-8').read()
for n in('align500','hc500'): os.makedirs(f'{W}/kg/{n}',exist_ok=True)
open(f'{W}/kg/align500/align500.py','w',encoding='utf-8').write(ka+TX+open(K+'align500_body.py',encoding='utf-8').read())
open(f'{W}/kg/hc500/hc500.py','w',encoding='utf-8').write('WORKER='+repr(ka+open(K+'hc500_worker.py',encoding='utf-8').read())+'\n'+TX+open(K+'hc500_main.py',encoding='utf-8').read())
# hc500b: code and the clean-speech syllable boundaries travel inside the script; the models come from the training notebook's output and are checked by hash
import hashlib; C=R+'/code/'; os.makedirs(f'{W}/kg/hc500b',exist_ok=True); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; Z=W+'/models/sherpa-onnx-zipformer-vi-int8-2025-04-20/'
SHA={**{f'model_{v}_cw0_w128.pt':h16(f'{R}/models/tone_v2/model_{v}_cw0_w128.pt') for v in 'ABC'},**{n:h16(Z+n) for n in('encoder-epoch-12-avg-8.int8.onnx','decoder-epoch-12-avg-8.onnx','joiner-epoch-12-avg-8.int8.onnx','tokens.txt')}}
open(f'{W}/kg/hc500b/hc500b.py','w',encoding='utf-8').write('FILES='+repr({n:open(C+n,encoding='utf-8').read() for n in('tcommon.py','tdata.py','tnet.py')})+'\nMETA='+repr(open(W+'/kg/score/meta.json',encoding='utf-8').read())+'\nSHA='+repr(SHA)+'\n'+open(K+'hc500b_body.py',encoding='utf-8').read())
for n in('align500','hc500','hc500b'): f=f'{W}/kg/{n}/{n}.py'; compile(open(f,encoding='utf-8').read(),f,'exec'); print(f,os.path.getsize(f)//1024,'KB')
