# build the single-file Kaggle script of docs/protocol_mechanism.md. usage: kbuild_mech.py <work dir> <repo root>   (needs kg/score/meta.json and kg/score/seg.b85 from mkseg.py)
import sys,os,hashlib; W,R=sys.argv[1:3]; C=R+'/code/'; h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; Z=W+'/models/sherpa-onnx-zipformer-vi-int8-2025-04-20/'
SHA={**{f'model_{v}_cw0_w128.pt':h16(f'{R}/models/tone_v2/model_{v}_cw0_w128.pt') for v in 'ABC'},**{n:h16(Z+n) for n in('encoder-epoch-12-avg-8.int8.onnx','decoder-epoch-12-avg-8.onnx','joiner-epoch-12-avg-8.int8.onnx','tokens.txt')}}
os.makedirs(W+'/kg/mech',exist_ok=True); f=W+'/kg/mech/mech.py'; rd=lambda p:open(p,encoding='utf-8').read()
open(f,'w',encoding='utf-8').write('FILES='+repr({n:rd(C+n) for n in('tcommon.py','tdata.py','seglab.py','mnet.py')})+'\nMETA='+repr(rd(W+'/kg/score/meta.json'))+'\nSEG='+repr(rd(W+'/kg/score/seg.b85'))+'\nSHA='+repr(SHA)+'\n'+rd(R+'/kaggle/mech_body.py'))
compile(rd(f),f,'exec'); print(f,os.path.getsize(f)//1024,'KB')
