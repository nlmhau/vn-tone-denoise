# build the single-file Kaggle script of amendment 4 in docs/protocol_mechanism.md. usage: kbuild_large75.py <work dir> <repo root>
import sys,os,hashlib; W,R=sys.argv[1:3]; h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; Z=W+'/models/sherpa-onnx-zipformer-vi-int8-2025-04-20/'
SHA={n:h16(Z+n) for n in('encoder-epoch-12-avg-8.int8.onnx','decoder-epoch-12-avg-8.onnx','joiner-epoch-12-avg-8.int8.onnx','tokens.txt')}
os.makedirs(W+'/kg/large75',exist_ok=True); f=W+'/kg/large75/large75.py'; open(f,'w',encoding='utf-8').write('SHA='+repr(SHA)+'\n'+open(R+'/kaggle/large75_body.py',encoding='utf-8').read()); compile(open(f,encoding='utf-8').read(),f,'exec'); print(f,os.path.getsize(f)//1024,'KB')
