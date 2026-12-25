# Kaggle script for parts E, F, G, H and V of docs/protocol_intervention.md (built by kbuild_extra.py: FILES + META + TEXTS + SHA + this file).
# VT_JOB=sweep  (CPU notebook): the 500 sentences with the same noise at 10, 15 and 20 dB, enhanced, mixed; Zipformer, frozen tone classifiers, SNR estimates (part F)
# VT_JOB=vico   (CPU notebook): the test split of ViCocktail, nothing added; enhanced, mixed; alignment, Zipformer, frozen tone classifiers (part V)
# VT_JOB=asr    (GPU notebook, inputs: the outputs of the two notebooks above): PhoWhisper-small on their clips, Whisper-large-v3 on the ViCocktail clips, and the minimal pairs of part E
# VT_JOB=vimd75 (GPU notebook, input: the clips of the replication run): the 75% mix on ViMD with Zipformer, PhoWhisper-small and Whisper-large-v3 (part G)
# VT_JOB=level  (GPU notebook, input: the clips of the main run): every signal, the 75% mix and its two halves at the same level (RMS -26 dB) with Zipformer and PhoWhisper-small (part H)
# Transcripts of ViCocktail and what the recognisers make of them stay out of the repository: only error counts per clip are kept.
import subprocess,sys,os,glob,json,time,zipfile,hashlib,threading,zlib,base64
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); JOB=os.environ['VT_JOB']; NW=2 if LOCAL else 4; T0=time.time()
VICO='https://huggingface.co/datasets/nguyenvulebinh/ViCocktail/resolve/'+VREV+'/data/avvn-test-000000.tar'; W2V='https://huggingface.co/nguyenvulebinh/wav2vec2-base-vietnamese-250h/resolve/69e9000591623e5a4fc2f502407860bcdc0de0b2/'
REL='https://github.com/k2-fsa/sherpa-onnx/releases/download/'; ZN='sherpa-onnx-zipformer-vi-int8-2025-04-20'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:130],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; uq=lambda n:[f for _,f in sorted({os.path.basename(f):f for f in find(n)}.items())]
SC=TMP+'/score'; FT=TMP+'/ex'; [os.makedirs(d,exist_ok=True) for d in(SC,FT)]; sh("lscpu | grep -E 'Model name' | head -1")
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
open(SC+'/meta.json','w',encoding='utf-8').write(META); open(SC+'/texts.json','w',encoding='utf-8').write(zlib.decompress(base64.b85decode(TEXTS)).decode())
CPUJ=JOB in('sweep','vico'); DATA=os.environ['VT_DATA'] if LOCAL else TMP+'/data'; ZF=f'{DATA}/models/{ZN}'
if not LOCAL:
    for pk in('sherpa-onnx==2.0.4',)*(JOB!='asr')+('praat-parselmouth==0.4.7',)*(JOB not in('vimd75','level'))+('av',)*(JOB=='vico'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    os.makedirs(DATA+'/models/w2v',exist_ok=True); get=lambda a,f:f'curl -sfL --retry 5 --retry-all-errors -o {f} "{a}"'
    J=[get(REL+f'asr-models/{ZN}.tar.bz2',DATA+'/z.tar.bz2')+f' && tar xjf {DATA}/z.tar.bz2 -C {DATA}/models']*(JOB!='asr')+([get(REL+'speech-enhancement-models/gtcrn_simple.onnx',DATA+'/models/gtcrn.onnx'),get(REL+'speech-enhancement-models/dpdfnet2.onnx',DATA+'/models/dpdfnet2.onnx')] if CPUJ else [])
    J+=([get(W2V+f,f'{DATA}/models/w2v/{f}') for f in('config.json','pytorch_model.bin','vocab.json')]+[get(VICO,DATA+'/vico.tar')]) if JOB=='vico' else []
    J+=[sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"'] if JOB in('asr','vimd75') else []
    RC=[None]*len(J); th=[threading.Thread(target=lambda i=i:RC.__setitem__(i,sh(J[i]))) for i in range(len(J))]; [t.start() for t in th]; [t.join() for t in th]; assert not any(RC),RC
MD=os.path.dirname((find('model_C_cw0_w128.pt') or ['/'])[0]); PATH={**({n:f'{ZF}/{n}' for n in SHA if n.startswith(('encoder','decoder','joiner','tokens'))} if JOB!='asr' else {}),**({**{n:f'{MD}/{n}' for n in SHA if n.startswith('model_')},'gtcrn.onnx':DATA+'/models/gtcrn.onnx','dpdfnet2.onnx':DATA+'/models/dpdfnet2.onnx'} if CPUJ else {}),**({'w2v':DATA+'/models/w2v/pytorch_model.bin'} if JOB=='vico' else {})}
chk={n:h16(p)==SHA[n] for n,p in PATH.items()}; say('files identical to the ones used for the main results:',chk); assert all(chk.values())
AUD=uq('part*.npz'); CLIPS=uq('sweep_part*.npz')+uq('vico_part*.npz') if JOB=='asr' else uq('rep_part*.npz') if JOB=='vimd75' else AUD if JOB=='level' else []; WI={}
for f in AUD:
    for q in zipfile.ZipFile(f).namelist(): WI.setdefault(int(q.split('|')[0]),f)
say('job',JOB,'| clip files',len(CLIPS),'| sentences in the test audio',len(WI)); assert LIM or (len(WI)==500 if JOB in('sweep','asr','level') else True); assert CPUJ or CLIPS
PHO=([os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')] or [''])[0]; assert CPUJ or PHO
json.dump(dict(JOB=JOB,OUT=OUT,TMP=TMP,SC=SC,FT=FT,DATA=DATA,ZF=ZF,W2V=DATA+'/models/w2v',TAR=os.environ.get('VT_TAR',DATA+'/vico.tar'),WI=WI,CLIPS=CLIPS,PHO=PHO,LARGE=PHO if LOCAL else 'openai/whisper-large-v3',LIM=LIM,LOCAL=LOCAL,NW=NW),open(TMP+'/cfg.json','w'))
COMMON='''
import sys,os,io,json,glob,time,re,unicodedata as u,warnings,numpy as np; warnings.filterwarnings("ignore"); C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM,FT,NW,JOB=C["LIM"],C["FT"],C["NW"],C["JOB"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
cl=lambda h: re.sub(r"\\s+"," ",re.sub(r"[^\\w\\s]"," ",u.normalize("NFC",str(h).lower()))).strip()
i16=lambda x:(np.clip(x,-1,1)*32767).astype("int16"); fl=lambda x:x if x.dtype==np.float32 else x.astype("float32")/32767
def snr_(x): e=10*np.log10((x[:len(x)//320*320].reshape(-1,320)**2).mean(1)+1e-12); return float(np.percentile(e,95)-np.percentile(e,8))     # the estimator of protocol_500.md
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/exlock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
def text(f,o): open(f+".tmp","w",encoding="utf-8").write(chr(10).join(o)+chr(10)); os.rename(f+".tmp",f)
def zipformer():
    import sherpa_onnx as s; Z=C["ZF"]; R=s.OfflineRecognizer.from_transducer(encoder=Z+"/encoder-epoch-12-avg-8.int8.onnx",decoder=Z+"/decoder-epoch-12-avg-8.onnx",joiner=Z+"/joiner-epoch-12-avg-8.int8.onnx",tokens=Z+"/tokens.txt",num_threads=1)
    def f(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
    return f
def clips(f):                                                     # the clips of one file; for the 75% mix: noisy speech and three quarters DPDFNet2 plus one quarter noisy speech
    z=np.load(f)
    if JOB not in("vimd75","level"): return {k:z[k] for k in z.files}
    O={}
    if JOB=="level":                                              # equal level; spk25 and noi25: three quarters DPDFNet2 plus a quarter of the speech, or of the noise, in the noisy clip (as in amendment 5 of protocol_mechanism.md)
        for k in z.files:
            if not k.endswith("_noisy"): continue
            b=k[:-5]; y,e,x=fl(z[k]),fl(z[b+"dpdfnet2"]),fl(z[k.split("|")[0]+"|none_99_clean"]); a=float(y@x/(x@x)); A=dict(noisy=y,gtcrn=fl(z[b+"gtcrn"]),dpdfnet2=e,mix50=.5*y+.5*e,mix75=.25*y+.75*e,spk25=.75*e+.25*a*x,noi25=.75*e+.25*(y-a*x))
            for q,v in A.items(): O[b+q]=(v*(10**(-26/20)/max(float(np.sqrt((v**2).mean())),1e-6))).astype("float32")
        return O
    for k in z.files:
        if k.startswith("R_") and k.endswith("_noisy"): O[k]=z[k]; O[k[:-5]+"mix75"]=i16(.75*fl(z[k[:-5]+"dpdfnet2"])+.25*fl(z[k]))
    return O
'''
PROC='TAG="cpu"'+COMMON+'''
import pickle,tcommon as c; asr=zipformer(); E=c.Enh(C["DATA"]); ME=json.load(open(C["SC"]+"/meta.json"))
def items():
    if JOB=="sweep":
        for n,i in enumerate(sorted(C["WI"],key=int)[:LIM or None]):
            if n%NW!=g: continue
            z=np.load(C["WI"][i]); F=lambda q:fl(z[q]); x=F(f"{i}|none_99_clean"); A={}; S={"clean":snr_(x)}; k=10**(-5/20)
            for kind in("env","babble"):                          # y0=a0(x+n), y5=a5(x+kn): both scales and the noise follow exactly from the two stored mixtures
                y0,y5=F(f"{i}|{kind}_0_noisy"),F(f"{i}|{kind}_5_noisy"); (p,q),*_=np.linalg.lstsq(np.c_[y5,y0].astype("float64"),x.astype("float64"),rcond=None); a5,a0=1/(p*(1-k)),-k/(q*(1-k)); assert .05<a0<1.01 and .05<a5<1.01,(i,a0,a5); nz=y0/a0-x; S[f"{kind}_0"],S[f"{kind}_5"]=snr_(y0),snr_(y5)
                for sn in(10,15,20):
                    y=x+nz*10**(-sn/20); y=(y/max(1,np.abs(y).max())).astype("float32"); S[f"{kind}_{sn}"]=snr_(y); A[f"{kind}_{sn}_noisy"]=y
                    for m in("gtcrn","dpdfnet2"): A[f"{kind}_{sn}_{m}"]=E(m,y)
                    A[f"{kind}_{sn}_mix50"]=.5*A[f"{kind}_{sn}_dpdfnet2"]+.5*y
            yield i,ME["g"][int(i)],A,[(float(a),float(b),t) for a,b,t in ME["syl"].get(i) or []],S,None
    else:
        import tarfile,av,torch,parselmouth; torch.set_num_threads(1); exec(open(C["SC"]+"/kalign.py",encoding="utf-8").read(),globals()); net,V=w2v_load("cpu",C["W2V"]); t=tarfile.open(C["TAR"]); lab={}; M=[]
        for m in t:
            k,e=m.name.split(".",1)
            if e=="label": lab[k]=cl(t.extractfile(m).read().decode("utf-8"))
            elif e=="sample_id": M.append((k,t.extractfile(m).read().decode("utf-8").strip()))
        M=[(k,s) for k,s in M if len(lab[k].split())>=5][:LIM or None]
        for n,(k,sid) in enumerate(M):
            if n%NW!=g: continue
            q=av.open(io.BytesIO(t.extractfile(k+".video").read())); r=av.AudioResampler(format="s16",layout="mono",rate=16000); a=[]
            for f in q.decode(audio=0): a+=[w.to_ndarray().ravel() for w in r.resample(f)]
            x=np.concatenate(a+[w.to_ndarray().ravel() for w in r.resample(None)]).astype("float32")/32768; sn=snr_(x); x=(x/max(np.abs(x).max(),1e-4)*.5).astype("float32"); A={"nat_99_noisy":x}
            for m in("gtcrn","dpdfnet2"): A["nat_99_"+m]=E(m,x)
            A["nat_99_mix50"]=.5*A["nat_99_dpdfnet2"]+.5*x
            f=parselmouth.Sound(x.astype("float64"),16000).to_pitch_ac(time_step=.01,pitch_floor=75.,pitch_ceiling=500.).selected_array["frequency"]; f=f[f>0]; md=float(np.median(f)) if len(f) else 0.; G="MALE" if md<165 else "FEMALE"      # no gender label: pitch range from the median pitch of the unprocessed clip
            y=fl(i16(x)); al=ctc_align(net,V,y,lab[k],"cpu"); S_=c.syllables(dict(words=lab[k].split(),al=al["al"])) if al else []; yield k,G,A,S_,dict(sid=sid,snr=sn,sec=len(x)/16000,f0=md,g=G,aligned=bool(al)),lab[k]
H=[];FR={};PART={};INF={};nf=0;done=0
def flush():
    global PART,nf
    if PART: np.savez(f"{C['OUT']}/{JOB}_part{g}_{nf:02d}.npz",**PART); nf+=1; PART={}
for key,G,A,S,info,ref in items():
    cd={}; INF[key]=dict(info=info,ref=ref)
    for k,v in A.items(): w=i16(v); y=fl(w); PART[f"{key}|{k}"]=w; H.append(json.dumps({"k":f"{key}|{k}","hyp":asr(y)},ensure_ascii=False)); cd[k]=c.frames(y,G)
    FR[key]=dict(syl=S,cond=cd); done+=1
    if sum(len(v) for v in PART.values())>4e7: flush()
    if done%20==0: say("recordings",done,"elapsed",round(time.time()-T0),"s")
flush(); text(f"{FT}/{JOB}_zip_{g}.jsonl",H); json.dump(INF,open(f"{FT}/info_{g}.json","w"),ensure_ascii=False); pickle.dump(FR,open(f"{FT}/fr_{g}.pkl","wb")); say("done",done,"recordings",round(time.time()-T0),"s")
'''
ZIPW='TAG="cpu"'+COMMON+'''
asr=zipformer()
for f in C["CLIPS"]:
    b=os.path.basename(f)[:-4]
    for h in range(2 if JOB=="level" else 1):                     # half files, so that four workers end at about the same time
        if not claim(f"zip_{b}_{h}"): continue
        D=clips(f); K=list(D)[:LIM or None]; K=K[h::2] if JOB=="level" else K; text(f"{FT}/{JOB}_zip_{b}"+f"_{h}"*(JOB=="level")+".jsonl",[json.dumps({"k":k,"hyp":asr(fl(D[k]))},ensure_ascii=False) for k in K]); say("Zipformer",b,h,len(K),"clips",round(time.time()-T0),"s")
'''
GPUW='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,transformers; transformers.logging.set_verbosity_error(); from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP; dev="cuda" if torch.cuda.is_available() else "cpu"; dt=torch.float16 if dev=="cuda" else torch.float32
def pairs(m,p):                                                    # part E: scores of the correct syllable and of its rivals in tone and onset
    import minpairs as mp; TX=json.load(open(C["SC"]+"/texts.json",encoding="utf-8")); L=mp.lexicon(TX["train"]); I=sorted(C["WI"],key=int)[:LIM or None]; s=mp.Scorer(m,p.tokenizer); SIG=["none_99_clean"]+[f"{a}_{b}_{q}" for a in("env","babble") for b in(0,5) for q in("noisy","gtcrn","dpdfnet2","mix50")]; SIG=SIG[:3] if LIM else SIG
    for b in range(0,len(I),25):
        if not claim(f"pairs_{b}"): continue
        R=[];V=[];t1=time.time()
        for i in I[b:b+25]:
            z=np.load(C["WI"][i]); w=cl(TX["test"][int(i)]).split(); G=s.layout(w,mp.candidates(w,L)); x=[fl(z[f"{i}|{q}"]) for q in SIG]; x.append(np.zeros_like(x[0])); f=p.feature_extractor(x,sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
            with torch.no_grad():
                h=m.model.encoder(f).last_hidden_state; q=torch.cat([s.scores(G,h[a:a+6]) for a in range(0,len(h),6)])
                if b==0 and i==I[0]: r=m(encoder_outputs=(h[:2],),decoder_input_ids=torch.tensor(G["ids"][:G["n0"]],device=dev)[None].expand(2,-1)).logits.float(); d=float((m.proj_out(s.hidden(G,h[:2])[:,:G["n0"]]).float()-r).abs().max()); say("largest difference to the ordinary decoder",d); assert d<.6
            R.append(np.c_[np.full(len(G["rows"]),int(i)),np.array(G["rows"])].astype("int16")); V.append(q.T.cpu().numpy().astype("float32"))
        np.savez_compressed(f"{FT}/pairs_{b:03d}.npz",rows=np.concatenate(R),scores=np.concatenate(V),signals=np.array(SIG+["silence"])); say("minimal pairs",b,len(R),"sentences",round(time.time()-t1),"s")
def main():
    for name,path in(("pho",C["PHO"]),("large",C["LARGE"]))[:1 if JOB=="level" else 2]:
        p=WP.from_pretrained(path); m=WM.from_pretrained(path,torch_dtype=dt).to(dev).eval(); nc=0; t1=time.time()
        if name=="pho" and JOB=="asr": pairs(m,p)
        for f in C["CLIPS"]:
            b=os.path.basename(f)[:-4]
            if name=="large" and b.startswith("sweep"): continue
            if not claim(f"{name}_{b}"): continue
            D=clips(f); K=sorted(D,key=lambda q:len(D[q])); K=K[:3] if C["LOCAL"] else K; o=[]
            for a in range(0,len(K),24):
                q=K[a:a+24]; x=p.feature_extractor([D[k] if D[k].dtype==np.float32 else D[k].astype("float32")/32768 for k in q],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
                with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=12 if C["LOCAL"] else 225)
                o+=[json.dumps({"k":k,"hyp":h},ensure_ascii=False) for k,h in zip(q,p.batch_decode(r,skip_special_tokens=True))]
            text(f"{FT}/{JOB}_{name}_{b}.jsonl",o); nc+=len(K); say(name,b,nc,"clips",round(time.time()-t1),"s")
        del m
        if dev=="cuda": torch.cuda.empty_cache()
main()
'''
def run(W):                                                        # W: (script, number of copies, GPU?) started together
    for n,(code,k) in enumerate(W): open(f'{TMP}/w{n}.py','w',encoding='utf-8').write(code)
    env=dict(os.environ) if LOCAL else dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'); q=[subprocess.Popen([sys.executable,f'{TMP}/w{n}.py',TMP+'/cfg.json',str(g)],env=env) for n,(_,k) in enumerate(W) for g in range(k)]; rc=[x.wait() for x in q]; say('exit codes',rc); assert not any(rc)
if CPUJ:
    run([(PROC,NW)]); import pickle,numpy as np,pandas as pd,torch; sys.path.insert(0,SC); import tdata; from tnet import predict; torch.set_num_threads(NW); FR={};INF={};T_=[]
    for g in range(NW): FR.update(pickle.load(open(f'{FT}/fr_{g}.pkl','rb'))); INF.update(json.load(open(f'{FT}/info_{g}.json',encoding='utf-8')))
    K=sorted([k for k in FR if FR[k]['syl']],key=int); say('recordings',len(FR),'with usable syllables',len(K))
    for a in range(0,len(K),60):
        Z=tdata.windows({k:FR[k] for k in K[a:a+60]}); m=pd.DataFrame(Z['meta'],columns=['key','cond','j']); m['ref']=Z['y']
        for v in 'ABC': m[v]=predict(f'{MD}/model_{v}_cw0_w128.pt',Z)
        T_.append(m)
    m=pd.concat(T_,ignore_index=True); m.to_csv(f'{FT}/{JOB}_tone_syllables.csv.gz',index=False); json.dump(INF,open(f'{FT}/{JOB}_info.json','w',encoding='utf-8'),ensure_ascii=False); say('syllable rows',len(m),'| tone accuracy A, B, C, unprocessed clips',[round(float(100*(m[v]==m.ref)[m.cond.str.endswith('_noisy')].mean()),1) for v in 'ABC'])
else:
    import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); say('gpus',NG); run([(GPUW,NG)]+([(ZIPW,NW)] if JOB in('vimd75','level') else []))
with zipfile.ZipFile(f'{OUT}/{JOB}_small.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(FT+'/*.jsonl')+glob.glob(FT+'/pairs_*.npz')+glob.glob(FT+f'/{JOB}_*.csv.gz')+glob.glob(FT+f'/{JOB}_info.json')): zf.write(f,os.path.basename(f))
say('packed',os.path.getsize(f'{OUT}/{JOB}_small.zip')//1024,'KB | clip files',len(glob.glob(f'{OUT}/{JOB}_part*.npz')),'| done')
