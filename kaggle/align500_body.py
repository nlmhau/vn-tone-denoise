# Kaggle GPU script (built by kbuild.py: kalign.py + TEXTS + this file). Aligns the reference text on EVERY clip of the 500 test sentences.
# Needs the private audio dataset (part0..9.npz, keys "i|noise_snr_proc"). Output: al_own.json
import os,glob,time
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); LIM=int(os.environ.get('VT_LIMIT','0')); dev='cuda' if torch.cuda.is_available() else 'cpu'
TXT=json.loads(TEXTS); net,V=w2v_load(dev,os.environ.get('VT_W2V','')); F=sorted({f.split('/')[-1]:f for f in glob.glob(IN+'/**/part*.npz',recursive=True)}.values()); assert len(F)==10 or LIM,F
SH=os.environ.get('VT_SHARD','')   # 'k/n': only every n-th part starting at k (for several CPU processes)
if SH: F=F[int(SH.split('/')[0])::int(SH.split('/')[1])]
out={}; t=time.time(); c=0; bad=[]
for f in F[:1] if LIM else F:
    z=np.load(f)
    for k in (z.files[:LIM] if LIM else z.files):
        r=ctc_align(net,V,z[k].astype('float32')/32767,TXT[int(k.split('|')[0])],dev); c+=1
        if r is None: bad.append(k)
        else: out[k]=r
        if c%200==0: print(time.strftime('%T'),c,'clips',round(time.time()-t),'s',flush=True)
    print(f[-9:],c,'clips',round(time.time()-t),'s | failed',len(bad),flush=True)
json.dump(out,open(OUT+'/al_own'+('_'+SH.split('/')[0] if SH else '')+'.json','w')); print('device',dev,'aligned',len(out),'failed',bad[:20])
