# Kaggle GPU script for amendment 2 of docs/protocol_mechanism.md (built by kbuild_fill.py: FILES + META + SHA + this file).
# Inputs: datasets vn-tone-audio500 (test clips) and vn-tone-phowhisper-small; notebook output vn-tone-tonecnn (frozen tone classifiers); Whisper-large-v3 and the Zipformer model are downloaded.
# New clips: the DPDFNet2 output, or the clean recording, plus noise taken from ANOTHER sentence of the same condition. Two GPU workers transcribe with PhoWhisper and Whisper-large-v3, four CPU workers with Zipformer and compute the tone features.
import subprocess,sys,os,glob,json,time,zipfile,hashlib
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); T0=time.time()
ZURL='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
SC=TMP+'/score'; FT=TMP+'/fill'; os.makedirs(SC,exist_ok=True); os.makedirs(FT,exist_ok=True)
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
open(SC+'/meta.json','w',encoding='utf-8').write(META); find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
if LOCAL: ZF=os.environ['VT_ZF']
else:
    for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    import urllib.request,tarfile; urllib.request.urlretrieve(ZURL,TMP+'/z.tar.bz2'); tarfile.open(TMP+'/z.tar.bz2').extractall(TMP+'/zf'); ZF=os.path.dirname(glob.glob(TMP+'/zf/**/tokens.txt',recursive=True)[0])
MD=os.path.dirname(find('model_C_cw0_w128.pt')[0]); chk={n:h16(d+'/'+n)==x for d in(MD,ZF) for n,x in SHA.items() if os.path.exists(d+'/'+n)}; say('files identical to the ones used for the main results:',chk); assert len(chk)==len(SHA) and all(chk.values())
AUD=[f for _,f in sorted({os.path.basename(f):f for f in find('part*.npz')}.items())]; say('audio parts',len(AUD)); assert LIM or len(AUD)==10
PHO=[os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')][0]
if not LOCAL: sh(sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"')
json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,FT=FT,ZF=ZF,ASR=[('pho',PHO),('large',PHO if LOCAL else 'openai/whisper-large-v3')],AUD=AUD,LIM=LIM,LOCAL=LOCAL),open(TMP+'/cfg.json','w'))

COMMON='''
import sys,os,json,time,numpy as np; C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM=C["LIM"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/lock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
def clips(k):
    # y = noisy, x = clean, e = enhanced; noise part of y: r = y - a x (a: least squares, 1 unless the mixture was scaled down to avoid clipping).
    # n = r of the next sentence in this tenth of the list, repeated or cut to length, scaled to the level of the noise in y. It holds nothing of the utterance.
    z=np.load(C["AUD"][k]); I=sorted({int(q.split("|")[0]) for q in z.files}); D={}; F=lambda q:z[q].astype("float32")/32767; CO=[f"{a}_{b}" for a in("babble","env") for b in(0,5)]; info=[]
    for m,i in enumerate(I[:LIM or None]):
        x=F(f"{i}|none_99_clean")
        for c in CO:
            y,e=F(f"{i}|{c}_noisy"),F(f"{i}|{c}_dpdfnet2"); a=float(y@x/(x@x)); r=y-a*x; j=I[(m+1)%len(I)]; xj,yj=F(f"{j}|none_99_clean"),F(f"{j}|{c}_noisy"); n=yj-float(yj@xj/(xj@xj))*xj; n=np.tile(n,int(np.ceil(len(x)/len(n))))[:len(x)]; n=(n*np.sqrt((r**2).mean()/(n**2).mean())).astype("float32")
            D[f"{i}|{c}_fill25"]=e+.25*n; D[f"{i}|{c}_fill50"]=e+.5*n; D[f"{i}|{c}_cfill25"]=(a*x+.25*n).astype("float32"); info.append((i,c,a,float(10*np.log10((a*x@(a*x))/(r@r))),float(np.corrcoef(r,n)[0,1])))
            if k==0: D[f"{i}|{c}_dpdfnet2"]=e            # known transcripts, to check the decoders
    return D,info
'''
GPU='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,transformers; transformers.logging.set_verbosity_error(); from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP; dev="cuda" if torch.cuda.is_available() else "cpu"; dt=torch.float16 if dev=="cuda" else torch.float32
for name,path in C["ASR"]:
    p=WP.from_pretrained(path); m=WM.from_pretrained(path,torch_dtype=dt).to(dev).eval()
    for k in range(len(C["AUD"])):
        if not claim(f"{name}_{k}"): continue
        t1=time.time(); D,_=clips(k); K=sorted(D,key=lambda q:len(D[q])); o=[]
        for a in range(0,len(K),24):
            b=K[a:a+24]; x=p.feature_extractor([D[q]*32767/32768 for q in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
            with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225)
            o+=[json.dumps({"k":q,"hyp":h},ensure_ascii=False) for q,h in zip(b,p.batch_decode(r,skip_special_tokens=True))]
        open(f"{C['FT']}/{name}_{k}.jsonl","w",encoding="utf-8").write(chr(10).join(o)+chr(10)); say(name,"part",k,len(K),"clips",round(time.time()-t1),"s")
    del m
    if dev=="cuda": torch.cuda.empty_cache()
'''
CPU='TAG="cpu"'+COMMON+'''
import sherpa_onnx as s,tcommon as c,tdata,torch; from mnet import Net; torch.set_num_threads(1); ZF=C["ZF"]; ME=json.load(open(C["SC"]+"/meta.json")); G=ME["g"]
R=s.OfflineRecognizer.from_transducer(encoder=ZF+"/encoder-epoch-12-avg-8.int8.onnx",decoder=ZF+"/decoder-epoch-12-avg-8.onnx",joiner=ZF+"/joiner-epoch-12-avg-8.int8.onnx",tokens=ZF+"/tokens.txt",num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
nets={}
for v in "ABC": m=torch.load(f"{C['MD'] if 'MD' in C else ''}/model_{v}_cw0_w128.pt",map_location="cpu",weights_only=True); net=Net(m["cin"],m["width"],6); net.load_state_dict(m["state"]); nets[v]=net.eval()
for k in range(len(C["AUD"])):
    if not claim(f"cpu_{k}"): continue
    t1=time.time(); D,info=clips(k); o=[json.dumps({"k":q,"hyp":asr(x)},ensure_ascii=False) for q,x in D.items()]; open(f"{C['FT']}/zip_{k}.jsonl","w",encoding="utf-8").write(chr(10).join(o)+chr(10)); json.dump(info,open(f"{C['FT']}/info_{k}.json","w")); say("zipformer part",k,len(o),"clips",round(time.time()-t1),"s"); X={}
    for q,x in D.items():
        i,cd=q.split("|"); i=int(i); S=[(float(a),float(b),t) for a,b,t in ME["syl"].get(str(i),[])]
        if S: X.setdefault(i,dict(syl=S,cond={}))["cond"][cd]=c.frames(x,G[i])
    Z=tdata.windows(X); P=torch.from_numpy(Z["P"].astype("float32")); M=torch.from_numpy(Z["M"].astype("float32"))/3; XX=torch.from_numpy(Z["X"].astype("float32")); du=torch.from_numpy(Z["dur"]); pr=[]
    with torch.no_grad():
        for v in "ABC": I=torch.cat(([P] if v in "AC" else [])+([M] if v in "BC" else [])+[XX],2).transpose(1,2); pr.append(torch.cat([nets[v](I[a:a+2048],du[a:a+2048]) for a in range(0,len(I),2048)]).argmax(1).numpy())
    np.savez_compressed(f"{C['FT']}/tone_{k}.npz",i=np.array([m[0] for m in Z["meta"]]),cond=np.array([m[1] for m in Z["meta"]]),j=np.array([m[2] for m in Z["meta"]]),ref=Z["y"],pred=np.stack(pr,1).astype("int8")); say("tone part",k,len(Z["y"]),"rows",round(time.time()-t1),"s")
'''
cf=json.load(open(TMP+'/cfg.json')); cf['MD']=MD; json.dump(cf,open(TMP+'/cfg.json','w'))
for n,t in(('gpu',GPU),('cpu',CPU)): open(f'{TMP}/{n}.py','w').write(t)
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); say('gpu workers',NG); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1') if not LOCAL else dict(os.environ)
q=[subprocess.Popen([sys.executable,f'{TMP}/{n}.py',TMP+'/cfg.json',str(g)],env=env) for n,k in(('gpu',NG),('cpu',2 if LOCAL else 4)) for g in range(k)]; rc=[x.wait() for x in q]; say('exit codes',rc); assert not any(rc)
with zipfile.ZipFile(OUT+'/fill_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(FT+'/*')): zf.write(f,os.path.basename(f))
say('packed',os.path.getsize(OUT+'/fill_results.zip')//1024,'KB | files',len(glob.glob(FT+'/*')),'| done')
