# Kaggle GPU script for amendment 4 of docs/protocol_mechanism.md (built by kbuild_large75.py: SHA + this file).
# GPU: Whisper-large-v3 on the 25% and the 75% mix of DPDFNet2 output and noisy signal. CPU: Zipformer once more on the clean, noisy, DPDFNet2 and mixed clips, to measure the effect of the processor.
import subprocess,sys,os,glob,json,time,zipfile,hashlib
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); T0=time.time()
ZURL='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
FT=TMP+'/l75'; os.makedirs(FT,exist_ok=True); find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; sh("lscpu | grep -E 'Model name|Flags' | tr ' ' '\\n' | grep -E 'Xeon|EPYC|avx|vnni|amx' | tr '\\n' ' '")
if LOCAL: ZF=os.environ['VT_ZF']
else:
    if sh(f'{sys.executable} -m pip install -q sherpa-onnx==2.0.4'): sh(f'{sys.executable} -m pip install -q sherpa-onnx')
    import urllib.request,tarfile; urllib.request.urlretrieve(ZURL,TMP+'/z.tar.bz2'); tarfile.open(TMP+'/z.tar.bz2').extractall(TMP+'/zf'); ZF=os.path.dirname(glob.glob(TMP+'/zf/**/tokens.txt',recursive=True)[0]); sh(sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"')
chk={n:h16(ZF+'/'+n)==x for n,x in SHA.items()}; say('model files identical to the ones used for the main results:',chk); assert all(chk.values())
AUD=[f for _,f in sorted({os.path.basename(f):f for f in find('part*.npz')}.items())]; say('audio parts',len(AUD)); assert LIM or len(AUD)==10
json.dump(dict(TMP=TMP,FT=FT,ZF=ZF,LG=os.environ.get('VT_LARGE','openai/whisper-large-v3'),AUD=AUD,LIM=LIM,LOCAL=LOCAL),open(TMP+'/cfg.json','w'))
COMMON='''
import sys,os,json,time,numpy as np; C=json.load(open(sys.argv[1])); g=int(sys.argv[2])
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/lock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
def clips(k,gpu):
    z=np.load(C["AUD"][k]); I=sorted({int(q.split("|")[0]) for q in z.files}); D={}; F=lambda q:z[q].astype("float32")/32767
    for i in I[:C["LIM"] or None]:
        if not gpu: D[f"{i}|none_99_clean"]=F(f"{i}|none_99_clean")
        for c in [f"{a}_{b}" for a in("babble","env") for b in(0,5)]:
            y,e=F(f"{i}|{c}_noisy"),F(f"{i}|{c}_dpdfnet2"); D[f"{i}|{c}_mix25"]=.75*y+.25*e; D[f"{i}|{c}_mix75"]=.25*y+.75*e
            if not gpu: D[f"{i}|{c}_noisy"]=y; D[f"{i}|{c}_dpdfnet2"]=e; D[f"{i}|{c}_mix50"]=F(f"{i}|{c}_mix50")
            elif k==0: D[f"{i}|{c}_dpdfnet2"]=e          # known transcripts, to check the decoder
    return D
'''
GPU='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,transformers; transformers.logging.set_verbosity_error(); from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP; dev="cuda" if torch.cuda.is_available() else "cpu"; dt=torch.float16 if dev=="cuda" else torch.float32
p=WP.from_pretrained(C["LG"]); m=WM.from_pretrained(C["LG"],torch_dtype=dt).to(dev).eval()
for k in range(len(C["AUD"])):
    if not claim(f"large_{k}"): continue
    t1=time.time(); D=clips(k,True); K=sorted(D,key=lambda q:len(D[q])); o=[]
    for a in range(0,len(K),24):
        b=K[a:a+24]; x=p.feature_extractor([D[q]*32767/32768 for q in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
        with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225)
        o+=[json.dumps({"k":q,"hyp":h},ensure_ascii=False) for q,h in zip(b,p.batch_decode(r,skip_special_tokens=True))]
    open(f"{C['FT']}/large_{k}.jsonl","w",encoding="utf-8").write(chr(10).join(o)+chr(10)); say("Whisper-large-v3 part",k,len(K),"clips",round(time.time()-t1),"s")
'''
CPU='TAG="cpu"'+COMMON+'''
import sherpa_onnx as s; ZF=C["ZF"]; R=s.OfflineRecognizer.from_transducer(encoder=ZF+"/encoder-epoch-12-avg-8.int8.onnx",decoder=ZF+"/decoder-epoch-12-avg-8.onnx",joiner=ZF+"/joiner-epoch-12-avg-8.int8.onnx",tokens=ZF+"/tokens.txt",num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
for k in range(len(C["AUD"])):
    if not claim(f"cpu_{k}"): continue
    t1=time.time(); D=clips(k,False); o=[json.dumps({"k":q,"hyp":asr(x)},ensure_ascii=False) for q,x in D.items()]; open(f"{C['FT']}/zip_{k}.jsonl","w",encoding="utf-8").write(chr(10).join(o)+chr(10)); say("Zipformer part",k,len(o),"clips",round(time.time()-t1),"s")
'''
for n,t in(('gpu',GPU),('cpu',CPU)): open(f'{TMP}/{n}.py','w').write(t)
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); say('gpu workers',NG); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1') if not LOCAL else dict(os.environ)
q=[subprocess.Popen([sys.executable,f'{TMP}/{n}.py',TMP+'/cfg.json',str(g)],env=env) for n,k in(('gpu',NG),('cpu',1 if LOCAL else 4)) for g in range(k)]; rc=[x.wait() for x in q]; say('exit codes',rc); assert not any(rc)
with zipfile.ZipFile(OUT+'/large75_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(FT+'/*')): zf.write(f,os.path.basename(f))
say('packed',os.path.getsize(OUT+'/large75_results.zip')//1024,'KB | files',len(glob.glob(FT+'/*')),'| done')
