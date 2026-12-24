# Kaggle GPU script for amendment 1 of docs/protocol_mechanism.md (built by kbuild_enc.py: SEGLAB + META + SEG + FOLD + SHA + this file).
# Inputs: datasets vn-tone-audio500 (test clips) and vn-tone-phowhisper-small; notebook output vn-tone-hc500 (HarmoChrono clips); Whisper-large-v3 and the Zipformer model are downloaded.
# Step 1: encoder states averaged over three parts of every syllable (two GPU workers for the Whisper models, four CPU workers for Zipformer). Step 2: linear probes, five-fold cross-validation.
import subprocess,sys,os,glob,json,time,zipfile,zlib,base64,hashlib
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); T0=time.time()
ZURL='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
SC=TMP+'/score'; FT=TMP+'/enc'; os.makedirs(SC,exist_ok=True); os.makedirs(FT,exist_ok=True)
open(SC+'/seglab.py','w',encoding='utf-8').write(SEGLAB); open(SC+'/meta.json','w',encoding='utf-8').write(META); open(SC+'/seg.json','wb').write(zlib.decompress(base64.b85decode(SEG)))
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
if LOCAL: ZF=os.environ['VT_ZF']
else:
    for pk in('sherpa-onnx==2.0.4','onnxruntime','kaldi-native-fbank'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    import urllib.request,tarfile; urllib.request.urlretrieve(ZURL,TMP+'/z.tar.bz2'); tarfile.open(TMP+'/z.tar.bz2').extractall(TMP+'/zf'); ZF=os.path.dirname(glob.glob(TMP+'/zf/**/tokens.txt',recursive=True)[0])
chk={n:h16(ZF+'/'+n)==x for n,x in SHA.items()}; say('Zipformer files identical to the ones used for the main results:',chk); assert all(chk.values())
AUD=[f for _,f in sorted({os.path.basename(f):f for f in find('part*.npz')}.items())]; HCF=[f for _,f in sorted({os.path.basename(f):f for f in find('hc_part*.npz')}.items())]; say('audio parts',len(AUD),'hc parts',len(HCF)); assert LIM or len(AUD)==len(HCF)==10
PHO=[os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')][0]
MOD=[dict(name='pho',path=PHO,layers=[0,2,4,6,8,10,12],mix=1),dict(name='large',path=PHO if LOCAL else 'openai/whisper-large-v3',layers=[0,6,12] if LOCAL else [0,8,16,24,32],mix=0)]
if not LOCAL: sh(sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"')
json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,FT=FT,ZF=ZF,MOD=MOD,AUD=AUD,HCF=HCF,LIM=LIM,LOCAL=LOCAL,FOLD=FOLD),open(TMP+'/cfg.json','w'))

COMMON='''
import sys,os,json,time,numpy as np; C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM=C["LIM"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/lock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
SY={int(k):v for k,v in json.load(open(C["SC"]+"/meta.json"))["syl"].items()}
def weights(S,t):                                              # (3 x syllables, frames): mean over the frames of each third of the widened syllable
    W=np.zeros((3*len(S),len(t)),"float32")
    for j,(a,b,_) in enumerate(S):
        e=np.linspace(max(0,a-.04),b+.04,4)
        for q in range(3):
            m=(t>=e[q])&(t<e[q+1]); m=m if m.any() else np.arange(len(t))==np.abs(t-(e[q]+e[q+1])/2).argmin(); W[3*j+q,m]=1/m.sum()
    return W
def part(k):                                                   # all clips of one tenth of the sentences
    D={}
    for f in(C["AUD"][k],C["HCF"][k]):
        z=np.load(f); ids=sorted({int(x.split("|")[0]) for x in z.files})[:LIM or None]; D.update({x:z[x] for x in z.files if int(x.split("|")[0]) in ids})
    return {x:v for x,v in D.items() if int(x.split("|")[0]) in SY and SY[int(x.split("|")[0])]}
'''
GPU='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch; from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP; dev="cuda" if torch.cuda.is_available() else "cpu"; dt=torch.float16 if dev=="cuda" else torch.float32
for M in C["MOD"]:
    p=WP.from_pretrained(M["path"]); m=WM.from_pretrained(M["path"],torch_dtype=dt); E=m.model.encoder.to(dev).eval(); del m; L=len(E.layers); H={}; one=lambda o:o[0] if isinstance(o,tuple) else o; pos=E.embed_positions.weight
    E.layers[0].register_forward_pre_hook(lambda mod,a,kw:H.__setitem__(0,(a[0] if a else kw["hidden_states"]).float()-pos.float()),with_kwargs=True)
    for l in M["layers"]:
        if 0<l<L: E.layers[l-1].register_forward_hook(lambda mod,a,o,l=l:H.__setitem__(l,one(o)))
    E.layer_norm.register_forward_hook(lambda mod,a,o:H.__setitem__(L,o)); assert M["layers"][-1]==L
    if g==0: say(M["name"],"layers",L,"width",E.config.d_model)
    for k in range(len(C["AUD"])):
        if not claim(f"enc_{M['name']}_{k}"): continue
        t1=time.time(); D=part(k); K=[x for x in sorted(D) if M["mix"] or "mix" not in x]; R={l:[] for l in M["layers"]}; row=[]; t=np.arange(1500)*.02
        for a in range(0,len(K),24):
            b=K[a:a+24]; x=p.feature_extractor([D[q].astype("float32")/32768 for q in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt); H.clear()
            with torch.no_grad(): E(x)
            for n,q in enumerate(b):
                i,c=q.split("|"); T=int(min(1500,np.ceil(len(D[q])/320))); W=torch.from_numpy(weights(SY[int(i)],t[:T])).to(dev)
                for l in M["layers"]: R[l].append((W@H[l][n,:T].float()).reshape(len(SY[int(i)]),-1).half().cpu().numpy())
                row+=[(int(i),c,j) for j in range(len(SY[int(i)]))]
        for l in M["layers"]: v=np.concatenate(R[l]); assert np.isfinite(v).all(); np.save(f"{C['FT']}/{M['name']}_{l}_{k}.npy",v)
        json.dump(row,open(f"{C['FT']}/{M['name']}_row_{k}.json","w")); say(M["name"],"part",k,len(K),"clips",len(row),"syllable rows",round(time.time()-t1),"s")
    del E; H.clear()
    if dev=="cuda": torch.cuda.empty_cache()
'''
CPU='TAG="cpu"'+COMMON+'''
import onnxruntime as ort,kaldi_native_fbank as knf,sherpa_onnx as s; ZF=C["ZF"]; so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1; so.log_severity_level=3; N=[ort.InferenceSession(ZF+"/"+f,so,providers=["CPUExecutionProvider"]) for f in("encoder-epoch-12-avg-8.int8.onnx","decoder-epoch-12-avg-8.onnx","joiner-epoch-12-avg-8.int8.onnx")]
def fb(x):
    o=knf.FbankOptions(); o.frame_opts.dither=0; o.frame_opts.snip_edges=False; o.frame_opts.samp_freq=16000; o.mel_opts.num_bins=80; o.mel_opts.high_freq=-400; f=knf.OnlineFbank(o); f.accept_waveform(16000,x.tolist()); f.input_finished(); return np.stack([f.get_frame(i) for i in range(f.num_frames_ready)])
tok={int(l.rsplit(" ",1)[1]):l.rsplit(" ",1)[0] for l in open(ZF+"/tokens.txt",encoding="utf-8") if l.strip()}
def greedy(e):
    y=[0,0]; o=[]; de=lambda: N[1].run(None,{"y":np.array([y],"int64")})[0]; d=de()
    for t in range(len(e)):
        k=int(N[2].run(None,{"encoder_out":e[t:t+1],"decoder_out":d})[0][0].argmax())
        if k: o.append(k); y=y[1:]+[k]; d=de()
    return "".join(tok[k] for k in o).replace("\\u2581"," ").strip().lower()
R=s.OfflineRecognizer.from_transducer(encoder=ZF+"/encoder-epoch-12-avg-8.int8.onnx",decoder=ZF+"/decoder-epoch-12-avg-8.onnx",joiner=ZF+"/joiner-epoch-12-avg-8.int8.onnx",tokens=ZF+"/tokens.txt",num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text.strip().lower()
for k in range(len(C["AUD"])):
    if not claim(f"enc_zip_{k}"): continue
    t1=time.time(); D=part(k); K=sorted(D); CO=sorted({q.split("|")[1] for q in K}); V=[]; row=[]; Q=[]
    for q in K:
        i,c=q.split("|"); i=int(i); x=D[q].astype("float32")/32767; f=fb(x).astype("float32"); e,n=N[0].run(None,{"x":f[None],"x_lens":np.array([len(f)],"int64")}); e=e[0][:int(n[0])]; S=SY[i]
        V.append((weights(S,.055+.04*np.arange(len(e)))@e).reshape(len(S),-1).astype("float16")); row+=[(i,c,j) for j in range(len(S))]
        if CO.index(c)==i%len(CO): a,b=greedy(e),asr(x); Q.append((q,a,b))   # one clip per sentence, conditions in turn
    np.save(f"{C['FT']}/zip_1_{k}.npy",np.concatenate(V)); json.dump(row,open(f"{C['FT']}/zip_row_{k}.json","w")); json.dump(Q,open(f"{C['FT']}/zipcheck_{k}.json","w"),ensure_ascii=False); say("zipformer part",k,len(K),"clips",len(row),"rows | same transcript as sherpa-onnx",sum(a==b for _,a,b in Q),"of",len(Q),round(time.time()-t1),"s")
'''
PROBE='TAG="probe"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,torch.nn.functional as F; from seglab import seg; dev="cuda" if torch.cuda.is_available() else "cpu"; TE=json.load(open(C["SC"]+"/seg.json"))["te"]; TN=["ngang","huyền","sắc","hỏi","ngã","nặng"]; NP=len(C["AUD"])
def fit(X,Y,K,steps):
    D=X.shape[1]; W=torch.zeros(D,sum(K),device=dev,requires_grad=True); b=torch.zeros(sum(K),device=dev,requires_grad=True); opt=torch.optim.AdamW([W,b],2e-3,weight_decay=.05); sc=torch.optim.lr_scheduler.LambdaLR(opt,lambda s:1-s/steps)
    for s in range(steps):
        o=(X@W+b).split(K,1); loss=sum(F.cross_entropy(a,y) for a,y in zip(o,Y)); opt.zero_grad(); loss.backward(); opt.step(); sc.step()
    return W.detach(),b.detach(),[float((a.argmax(1)==y).float().mean()) for a,y in zip(o,Y)]
JOB=[(M["name"],l,l==M["layers"][-1]) for M in C["MOD"] for l in M["layers"]]+[("zip",1,True)]
for n,l,last in sorted(JOB,key=lambda j:-j[2]):
    if not claim(f"probe_{n}_{l}"): continue
    t1=time.time(); row=[tuple(r) for k in range(NP) for r in json.load(open(f"{C['FT']}/{n}_row_{k}.json"))]; X=torch.from_numpy(np.concatenate([np.load(f"{C['FT']}/{n}_{l}_{k}.npy") for k in range(NP)])).to(dev); assert len(X)==len(row)
    lab=[(TN.index(SY[i][j][2]),)+tuple(seg(TE[str(i)].split(" ")[j])) for i,_,j in row]; CL=[sorted({z[q] for z in lab}) for q in range(4)]; Y=np.array([[CL[q].index(z[q]) for q in range(4)] for z in lab]); K=[len(c) for c in CL]
    fo=np.array([C["FOLD"][i] for i,_,_ in row]); pr=np.array([c.split("_")[2] for _,c,_ in row]); Yt=torch.from_numpy(Y).to(dev); OUT={}
    for tag,use,st in [("nat",("clean","noisy"),400)]+([("multi",("clean","noisy","gtcrn","dpdfnet2"),400),("nat100",("clean","noisy"),100)] if last else []):
        P=np.full((len(row),4),-1,"int8"); tr=[]; ok=np.isin(pr,use)
        for f in range(5):
            a=torch.from_numpy(np.flatnonzero(ok&(fo!=f))).to(dev); e=np.flatnonzero(fo==f)
            if not len(e): continue
            A=X[a].float(); mu=A.mean(0); sd=A.std(0)+1e-5; W,b,acc=fit((A-mu)/sd,[Yt[a,q] for q in range(4)],K,20 if LIM else st); del A; tr.append(acc)
            for s in range(0,len(e),16384): q=e[s:s+16384]; o=(((X[torch.from_numpy(q).to(dev)].float()-mu)/sd)@W+b).split(K,1); P[q]=np.stack([z.argmax(1).cpu().numpy() for z in o],1)
        assert P.min()>=0; OUT[tag]=P; h=P==Y; say(n,l,tag,"training accuracy",np.round(100*np.mean(tr,0),1).tolist(),"| tone, onset, vowel, coda:",{c:[round(float(100*h[(pr==c),q].mean()),1) for q in range(4)] for c in("clean","noisy","gtcrn","dpdfnet2","hc") if (pr==c).any()},round(time.time()-t1),"s")
    CN=sorted({c for _,c,_ in row}); np.savez_compressed(f"{C['TMP']}/probe_{n}_{l}.npz",row=np.array([(i,CN.index(c),j) for i,c,j in row],"int16"),conds=np.array(CN),y=Y.astype("int8"),classes=np.array(json.dumps(CL,ensure_ascii=False)),**OUT); del X
    if dev=="cuda": torch.cuda.empty_cache()
'''
for n,t in(('gpu',GPU),('cpu',CPU),('probe',PROBE)): open(f'{TMP}/{n}.py','w').write(t)
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); say('gpu workers',NG); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1') if not LOCAL else dict(os.environ)
def run(jobs):
    q=[subprocess.Popen([sys.executable,f'{TMP}/{n}.py',TMP+'/cfg.json',str(g)],env=env) for n,k in jobs for g in range(k)]; rc=[x.wait() for x in q]; say('exit codes',rc); assert not any(rc)
run([('gpu',NG),('cpu',2 if LOCAL else 4)]); say('states extracted,',round(sum(os.path.getsize(f) for f in glob.glob(FT+'/*.npy'))/2**30,1),'GB'); run([('probe',NG)])
Q=[r for f in sorted(glob.glob(FT+'/zipcheck_*.json')) for r in json.load(open(f))]; json.dump(dict(clips=len(Q),same=sum(a==b for _,a,b in Q),different=[r for r in Q if r[1]!=r[2]]),open(OUT+'/enc_zipcheck.json','w'),ensure_ascii=False,indent=0)
with zipfile.ZipFile(OUT+'/enc_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(TMP+'/probe_*.npz'))+[OUT+'/enc_zipcheck.json']: zf.write(f,os.path.basename(f))
say('packed',os.path.getsize(OUT+'/enc_results.zip')//1024,'KB | Zipformer transcripts reproduced',sum(a==b for _,a,b in Q),'of',len(Q),'| done')
