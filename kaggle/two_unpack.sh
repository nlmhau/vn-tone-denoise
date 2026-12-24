#!/bin/bash
# two_unpack.sh <run number> <notebook>: unpacks a two-stream training run and stores the raw files in the repository
cd "$(dirname "$0")/.."; W=${VT_WORK:?set VT_WORK to the working folder that holds kg/}; PY=${VT_PY:-.venv/bin/python}; R=$1; shift; D=$W/kg/res_two$R; rm -rf $D; mkdir -p $D results/mechanism/two
$PY -I - $W $D "$@" <<'P'
import sys,zipfile,os; W,D=sys.argv[1:3]
for n in sys.argv[3:]:
    f=[x for x in('joint_results.zip','joint_partial.zip') if os.path.exists(f'{W}/kg/out_{n}/{x}')][0]; z=zipfile.ZipFile(f'{W}/kg/out_{n}/{f}'); print(n,f)
    for i in z.infolist():
        b=os.path.basename(i.filename)
        if b!=i.filename or not b.endswith(('.jsonl','.json','.npz')): print('  kept in the zip only:',i.filename); continue
        if b=='chk_0.jsonl' and os.path.exists(f'{D}/{b}'): print('  check file of both halves identical:',open(f'{D}/{b}','rb').read()==z.read(i)); continue
        assert not os.path.exists(f'{D}/{b}'),b; open(f'{D}/{b}','wb').write(z.read(i))
print(len(os.listdir(D)),'files')
P
$PY - $D $R <<'P'
import sys,glob,json,gzip,os,re,shutil,numpy as np; K,r=sys.argv[1:3]; O=f'results/mechanism/two/run{r}'; os.makedirs(O,exist_ok=True); n=set(re.sub(r'_\d+\.jsonl$','',os.path.basename(f)) for f in glob.glob(K+'/*.jsonl')); c={}
for k in sorted(n):
    q=[l for f in sorted(glob.glob(f'{K}/{k}_*.jsonl')) for l in open(f,encoding='utf-8') if l.strip()]; json.loads(q[0]); c[k]=len(q); g=gzip.GzipFile(f'{O}/{k}.jsonl.gz','wb',mtime=0); g.write(''.join(q).encode()); g.close()
print(c)
for g in('jgate','jtone','jfull'):
    Z=[np.load(f) for f in sorted(glob.glob(f'{K}/tone_{g}_*.npz'))]
    if Z: np.savez_compressed(f'{O}/tone_{g}.npz',**{k:np.concatenate([z[k] for z in Z]) for k in Z[0].files})
for f in glob.glob(K+'/log_*.json'): shutil.copy(f,O)
for g in('jgate','jtone','jfull'):
    f=f'{K}/share_{g}.json'
    if os.path.exists(f): s=json.load(open(f)); q=np.array([x[1] for x in s]); q32=q.astype(np.float32); assert (q32.astype(float)==q).all(); np.savez_compressed(f'{O}/share_{g}.npz',k=np.array([x[0] for x in s]),q=q32)
P
du -sh results/mechanism/two/run$R
