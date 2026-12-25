# build the single-file Kaggle script of parts C and D in docs/protocol_intervention.md. usage: kbuild_unseen.py <work dir> <repo root>   (needs kg/score/meta.json, kg/score/seg.b85, t2/train.csv)
import sys,os,hashlib,json,zlib,base64,csv; W,R=sys.argv[1:3]; C=R+'/code/'; h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
SHA={**{f'model_{v}_cw0_w128.pt':h16(f'{R}/models/tone_v2/model_{v}_cw0_w128.pt') for v in 'ABC'},'gtcrn.onnx':h16(W+'/models/gtcrn.onnx')}
G={r['key']:r['g'] for r in csv.DictReader(open(W+'/t2/train.csv',encoding='utf-8')) if r['split']=='train' and r['aug']=='True' and not r['key'].startswith('F_dev_')}
os.makedirs(W+'/kg/unseen',exist_ok=True); f=W+'/kg/unseen/unseen.py'; rd=lambda p:open(p,encoding='utf-8').read()
open(f,'w',encoding='utf-8').write('FILES='+repr({n:rd(C+n) for n in('tcommon.py','tdata.py','seglab.py','mnet.py','f0fid.py')})+'\nMETA='+repr(rd(W+'/kg/score/meta.json'))+'\nSEG='+repr(rd(W+'/kg/score/seg.b85'))+'\nGENDER='+repr(base64.b85encode(zlib.compress(json.dumps(G).encode(),9)).decode())+'\nSHA='+repr(SHA)+'\n'+rd(R+'/kaggle/unseen_body.py'))
compile(rd(f),f,'exec'); print(f,os.path.getsize(f)//1024,'KB | training sentences with noise',len(G))
