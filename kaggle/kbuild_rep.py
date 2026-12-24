# build the single-file Kaggle script of docs/protocol_replication.md. usage: kbuild_rep.py <work dir> <repo root>   -> <work dir>/kg/rep/rep.py
# The script carries the helper code, the FLEURS files and texts of the 500 test sentences (they are excluded from the natural-noise set) and the hashes of the model files used for the main results.
import sys,os,json,hashlib,pandas as pd; W,R=sys.argv[1:3]; h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; Z=W+'/models/sherpa-onnx-zipformer-vi-int8-2025-04-20/'
L=pd.read_csv(R+'/results/list_500.csv'); L=L[L.corpus=='fleurs']; assert len(L)==150; T5=json.dumps(dict(f=L.f.tolist(),txt=L.txt.tolist()),ensure_ascii=False)
SHA={**{f'model_{v}_cw0_w128.pt':h16(f'{R}/models/tone_v2/model_{v}_cw0_w128.pt') for v in 'ABC'},**{n:h16(Z+n) for n in('encoder-epoch-12-avg-8.int8.onnx','decoder-epoch-12-avg-8.onnx','joiner-epoch-12-avg-8.int8.onnx','tokens.txt')},
     'gtcrn.onnx':h16(W+'/models/gtcrn.onnx'),'dpdfnet2.onnx':h16(W+'/models/dpdfnet2.onnx'),'w2v':h16(W+'/models/w2v/pytorch_model.bin')}
F={n:open(f'{R}/code/{n}',encoding='utf-8').read() for n in('tcommon.py','tdata.py','tnet.py')}; F['kalign.py']=open(R+'/kaggle/kalign.py',encoding='utf-8').read()
os.makedirs(W+'/kg/rep',exist_ok=True); f=W+'/kg/rep/rep.py'; open(f,'w',encoding='utf-8').write('FILES='+repr(F)+'\nT500='+repr(T5)+'\nSHA='+repr(SHA)+'\n'+open(R+'/kaggle/rep_body.py',encoding='utf-8').read())
compile(open(f,encoding='utf-8').read(),f,'exec'); print(f,os.path.getsize(f)//1024,'KB | hashes',len(SHA))
