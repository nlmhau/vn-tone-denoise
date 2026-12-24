# Kaggle script for docs/protocol_replication.md (built by kaggle/kbuild_rep.py: FILES + T500 + SHA + this file).
# Stage 'cpu' (CPU notebook; input: the output of notebook vn-tone-tonecnn, i.e. the frozen tone classifiers). Downloads the ViMD test split, FLEURS-vi, ESC-50 and the models; picks the recordings by the
#   registered rule; mixes, enhances, aligns; Zipformer and the frozen classifiers on every clip. Output: rep_results.zip (small files, no audio) and the clips as rep_part*.npz for the next stage.
# Stage 'gpu' (GPU notebook; inputs: the output of the first notebook and dataset vn-tone-phowhisper-small). PhoWhisper-small in half precision; Whisper-large-v3 on the second GPU if VT_LARGE=1. Output: rep_asr.zip.
import subprocess,sys,os,glob,json,time,zipfile,hashlib,threading,traceback
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; STAGE=os.environ.get('VT_STAGE','cpu')
LIM=int(os.environ.get('VT_LIMIT','0')); NW=2 if LOCAL else 4; NREG=LIM or 100; NNAT=LIM or 150; WL=os.environ.get('VT_LARGE','0')=='1'; T0=time.time()
REV='3a5b30157034e7eadd5c75fae1a820c6f9383398'; VIMD='https://huggingface.co/datasets/nguyendv02/ViMD_Dataset/resolve/'+REV+'/data/test-%05d-of-00014.parquet'
W2V='https://huggingface.co/nguyenvulebinh/wav2vec2-base-vietnamese-250h/resolve/69e9000591623e5a4fc2f502407860bcdc0de0b2/'
REL='https://github.com/k2-fsa/sherpa-onnx/releases/download/'; ZN='sherpa-onnx-zipformer-vi-int8-2025-04-20'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:150],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
def run(code,name,n,*a,must=None):                               # n copies of a worker script, each with its number as last argument; must: the workers that have to succeed (default: all)
    f=f'{TMP}/{name}.py'; open(f,'w',encoding='utf-8').write(code); q=[subprocess.Popen([sys.executable,f,TMP+'/cfg.json',*map(str,a),str(g)]) for g in range(n)]; rc=[x.wait() for x in q]; say(name,'exit codes',rc); assert not any(rc[g] for g in(range(n) if must is None else must)),name; return rc

COMMON='''
import sys,os,io,json,time,zlib,glob,re,pickle,unicodedata as u,numpy as np; C=json.load(open(sys.argv[1])); g=int(sys.argv[-1]); T0=time.time(); sys.path.insert(0,C["SC"]); NW=C["NW"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
cl=lambda h: re.sub(r"\\s+"," ",re.sub(r"[^\\w\\s]"," ",u.normalize("NFC",str(h).lower()))).strip()
i16=lambda x:(np.clip(x,-1,1)*32767).astype("int16")
def snr_(x): e=10*np.log10((x[:len(x)//320*320].reshape(-1,320)**2).mean(1)+1e-12); return float(np.percentile(e,95)-np.percentile(e,8))     # the estimator of protocol_500.md
'''
# ---- stage cpu, step 1: every ViMD test recording and every FLEURS-vi training recording: length, SNR estimate, eligibility. Eligible ViMD audio is kept at 16 kHz, peak 0.5.
SCAN='TAG="scan"'+COMMON+'''
import soundfile as sf,pyarrow.parquet as pq,pandas as pd; from math import gcd; from scipy.signal import resample_poly; import tcommon as c
V=set(json.load(open(C["W2V"]+"/vocab.json")))
def ok_text(t):                                                  # at least 5 words; no digits, no letters outside the Vietnamese alphabet, no symbols that are read aloud; every character known to the alignment model
    w=cl(t).split(); return len(w)>=5 and not re.search(r"[0-9fjwz%$&@#+=<>*/\\\\^~|_°€£]",u.normalize("NFC",str(t).lower())) and all(ch in V for x in w for ch in x)
M=[]
for f in C["SHARDS"][g::NW]:
    pf=pq.ParquetFile(f); A={}; n0=len(M)
    for rg in range(pf.metadata.num_row_groups):
        for r in pf.read_row_group(rg).to_pylist():
            x,sr=sf.read(io.BytesIO(r["audio"]["bytes"]),dtype="float32"); x=x.mean(1) if x.ndim>1 else x
            if sr!=16000: k=gcd(sr,16000); x=resample_poly(x,16000//k,sr//k).astype("float32")
            dur=len(x)/16000; pk=float(np.abs(x).max()) if len(x) else 0.; el=bool(3<=dur<=15 and pk>1e-3 and ok_text(r["text"]))
            M.append(dict(file=r["filename"],region=r["region"],prov=r["province_name"],pcode=int(r["province_code"]),spk=r["speakerID"],gender=int(r["gender"]),dur=dur,snr=snr_(x) if len(x)>=3200 else 0.,ok=el,nw=len(cl(r["text"]).split()),text=r["text"] if el else "",shard=os.path.basename(f)))
            if el: A[r["filename"]]=i16(x/pk*.5)
    np.savez(f"{C['RP']}/va_{os.path.basename(f)}.npz",**A); say(os.path.basename(f),"records",len(M)-n0,"eligible",len(A),round(time.time()-T0),"s")
json.dump(M,open(f"{C['RP']}/vm_{g}.json","w"),ensure_ascii=False)
F=pd.read_csv(C["DATA"]+"/fleurs/vi_vn/train.tsv",sep="\\t",header=None,quoting=3,usecols=[0,1,3,6],names=["id","f","raw","txt","ch","n","g"]); Q=[]
for n,r in enumerate(F.itertuples()):
    if n%NW!=g: continue
    p=f"{C['DATA']}/fleurs/vi_vn/audio/train/{r.f}"
    if not os.path.exists(p): continue
    x=c.load(p); dur=len(x)/16000; pk=float(np.abs(x).max()) if len(x) else 0.
    Q.append(dict(file=r.f,id=int(r.id),g=str(r.g),dur=dur,snr=snr_(x) if len(x)>=3200 else 0.,ok=bool(3<=dur<=15 and pk>1e-3 and str(r.g) in("MALE","FEMALE") and ok_text(r.txt)),text=str(r.txt)))
json.dump(Q,open(f"{C['RP']}/fm_{g}.json","w"),ensure_ascii=False); say("FLEURS train recordings",len(Q),"eligible",sum(q["ok"] for q in Q),round(time.time()-T0),"s")
'''
# ---- stage cpu, step 2: the clips of every chosen recording, alignment, frame features, Zipformer
PROC='TAG="proc"'+COMMON+'''
import torch,sherpa_onnx as s,tcommon as c; torch.set_num_threads(1); exec(open(C["SC"]+"/kalign.py",encoding="utf-8").read())
L=json.load(open(C["RP"]+"/list.json",encoding="utf-8")); N=c.Noise(C["DATA"]); E=c.Enh(C["DATA"]); Z=C["ZF"]; net,V=w2v_load("cpu",C["W2V"])
R=s.OfflineRecognizer.from_transducer(encoder=Z+"/encoder-epoch-12-avg-8.int8.onnx",decoder=Z+"/decoder-epoch-12-avg-8.onnx",joiner=Z+"/joiner-epoch-12-avg-8.int8.onnx",tokens=Z+"/tokens.txt",num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
H={};FR={};AL={};PART={};np_=0;done=0;sec=0
def flush():
    global PART,np_
    if PART: np.savez(f"{C['OUT']}/rep_part{g}_{np_:02d}.npz",**PART); np_+=1; PART={}
for n,r in enumerate(L):
    if n%NW!=g: continue
    x=(np.load(r["src"])[r["file"]].astype("float32")/32767) if r["src"].endswith(".npz") else c.load(r["src"]); x=(x/np.abs(x).max()*.5).astype("float32"); A={}
    if r["part"]=="R":                                           # added noise, as in prep5.py
        A["none_99_clean"]=x
        for kind in("env","babble"):
            rng=np.random.default_rng(zlib.crc32(f"{r['file']}{kind}".encode())); nz=N(kind,len(x),rng); nz=nz*np.sqrt((x**2).mean()/(nz**2).mean())
            for sn in(0,5):
                y=x+nz*10**(-sn/20); y=(y/max(1,np.abs(y).max())).astype("float32"); A[f"{kind}_{sn}_noisy"]=y
                for k in("gtcrn","dpdfnet2"): e=E(k,y); A[f"{kind}_{sn}_{k}"]=e
                A[f"{kind}_{sn}_mix50"]=(.5*e+.5*y).astype("float32")
        base="none_99_clean"
    else:                                                        # natural noise: nothing added
        A["nat_99_noisy"]=x
        for k in("gtcrn","dpdfnet2"): e=E(k,x); A[f"nat_99_{k}"]=e
        A["nat_99_mix50"]=(.5*e+.5*x).astype("float32"); base="nat_99_noisy"
    A={k:i16(v) for k,v in A.items()}; W_=cl(r["text"]).split(); a=ctc_align(net,V,A[base].astype("float32")/32767,r["text"],"cpu"); S=c.syllables(dict(words=W_,al=a["al"])) if a else []
    AL[r["key"]]=dict(al=a["al"],score=a["score"]) if a else None; cd={}
    for k,v in A.items(): y=v.astype("float32")/32767; H[f"{r['key']}|{k}"]=asr(y); cd[k]=c.frames(y,r["g"]); PART[f"{r['key']}|{k}"]=v
    FR[r["key"]]=dict(syl=S,cond=cd); done+=1; sec+=len(x)/16000*len(A)
    if sum(len(v) for v in PART.values())>4e7: flush()
    if done%10==0: say("recordings",done,"clip seconds",round(sec),"elapsed",round(time.time()-T0),"s")
flush(); json.dump(H,open(f"{C['RP']}/zip_{g}.json","w"),ensure_ascii=False); json.dump(AL,open(f"{C['RP']}/al_{g}.json","w")); pickle.dump(FR,open(f"{C['RP']}/fr_{g}.pkl","wb")); say("done",done,"recordings",round(time.time()-T0),"s")
'''
# ---- stage gpu: one worker per GPU. Worker 0: PhoWhisper-small as in every later test of the paper (batches of 24 sorted by length, greedy, half precision). Worker 1: Whisper-large-v3 as in the main run.
GPUW='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,transformers; transformers.logging.set_verbosity_error(); from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP
dev="cuda" if torch.cuda.is_available() else "cpu"; nm=[C["PHO"],C["LARGE"]][g]; tag=["pho_fp16","whisper_large_v3"][g]; p=WP.from_pretrained(nm); m=WM.from_pretrained(nm,torch_dtype=torch.float16 if dev=="cuda" else torch.float32).to(dev).eval()
o=open(f"{C['RP']}/rep_{tag}.jsonl","w",encoding="utf-8"); n=0
for f in C["AUD"]:
    z=np.load(f); D={k:z[k].astype("float32") for k in z.files}; K=sorted(D,key=lambda k:len(D[k]))
    for a in range(0,len(K),24):
        b=K[a:a+24]; x=p.feature_extractor([D[k]/32768 for k in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,m.dtype)
        with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225)
        for k,h in zip(b,p.batch_decode(r,skip_special_tokens=True)): o.write(json.dumps({"k":k,"hyp":h},ensure_ascii=False)+chr(10)); n+=1
    o.flush(); say(tag,os.path.basename(f),n,"clips",round(time.time()-T0),"s")
o.close(); say(tag,"finished",n,"clips",round(time.time()-T0),"s")
'''
SC=TMP+'/score'; RP=TMP+'/rep'; os.makedirs(SC,exist_ok=True); os.makedirs(RP,exist_ok=True)
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)

def cpu():
    import numpy as np,pandas as pd,platform
    if LOCAL: DATA=os.environ['VT_DATA']; VD=os.environ['VT_VIMD']; MD=os.environ['VT_MD']
    else:
        DATA=TMP+'/data'; VD=DATA+'/vimd'
        for d in('vimd','fleurs','esc','models/w2v'): os.makedirs(f'{DATA}/{d}',exist_ok=True)
        for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4'):
            if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
        get=lambda a,f:f'curl -sfL --retry 5 --retry-all-errors -o {f} "{a}"'
        J=[get(VIMD%k,f'{VD}/test-{k:05d}.parquet') for k in range(14)]+[get(W2V+f,f'{DATA}/models/w2v/{f}') for f in('config.json','pytorch_model.bin','vocab.json')]+[
           get('https://storage.googleapis.com/xtreme_translations/FLEURS102/vi_vn.tar.gz',f'{DATA}/f.tgz')+f' && tar xzf {DATA}/f.tgz -C {DATA}/fleurs --wildcards "*audio/dev*" "*audio/train*" "*train.tsv" && rm {DATA}/f.tgz',
           get('https://codeload.github.com/karolpiczak/ESC-50/zip/refs/heads/master',f'{DATA}/e.zip')+f' && unzip -q {DATA}/e.zip "*/audio/*" "*/meta/esc50.csv" -d {DATA}/esc',
           get(REL+'speech-enhancement-models/gtcrn_simple.onnx',f'{DATA}/models/gtcrn.onnx'),get(REL+'speech-enhancement-models/dpdfnet2.onnx',f'{DATA}/models/dpdfnet2.onnx'),
           get(REL+f'asr-models/{ZN}.tar.bz2',f'{DATA}/z.tar.bz2')+f' && tar xjf {DATA}/z.tar.bz2 -C {DATA}/models']
        RC=[None]*len(J); sem=threading.Semaphore(6)
        def one(i):
            with sem: RC[i]=sh(J[i])
        th=[threading.Thread(target=one,args=(i,)) for i in range(len(J))]; [t.start() for t in th]; [t.join() for t in th]; assert not any(RC),RC
        MD=os.path.dirname(find('model_C_cw0_w128.pt')[0])
    ZF=f'{DATA}/models/{ZN}'; W2=f'{DATA}/models/w2v'; SHARDS=sorted(glob.glob(VD+'/test-*.parquet')); assert LOCAL or len(SHARDS)==14
    PATH={**{n:f'{MD}/{n}' for n in SHA if n.startswith('model_')},**{n:f'{ZF}/{n}' for n in SHA if n.startswith(('encoder','decoder','joiner','tokens'))},'gtcrn.onnx':f'{DATA}/models/gtcrn.onnx','dpdfnet2.onnx':f'{DATA}/models/dpdfnet2.onnx','w2v':W2+'/pytorch_model.bin'}
    chk={n:h16(PATH[n])==x for n,x in SHA.items()}; say('files identical to the ones used for the main results:',chk); assert len(chk)==10 and all(chk.values())
    json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,RP=RP,DATA=DATA,ZF=ZF,W2V=W2,SHARDS=SHARDS,NW=NW,LOCAL=LOCAL),open(TMP+'/cfg.json','w')); run(SCAN,'scan',NW)
    # ---- the choice of recordings (docs/protocol_replication.md); nothing below looks at any model output
    M=pd.DataFrame(sum([json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob(RP+'/vm_*.json'))],[])).sort_values('file',kind='stable').reset_index(drop=True); assert M.file.is_unique and (LOCAL or len(M)==2026),len(M)
    assert set(M.region)<={'North','Central','South'} and set(M.gender)<={0,1},(set(M.region),set(M.gender)); rng=np.random.default_rng(2026); ORD={}
    for reg in('North','Central','South'): q=M.index.values[(M.region==reg).values]; ORD[reg]=q[rng.permutation(len(q))]
    def pick(T):
        o={}
        for reg,idx in ORD.items():
            spk=set();pv={};keep=[]
            for i in idx:
                r=M.loc[i]
                if len(keep)==NREG: break
                if not r.ok or r.spk in spk or pv.get(r.prov,0)>=6 or r.snr<T: continue
                keep.append(int(i)); spk.add(r.spk); pv[r.prov]=pv.get(r.prov,0)+1
            o[reg]=keep
        return o
    T=32; steps=[]
    while True:
        S=pick(T); steps.append((T,{k:len(v) for k,v in S.items()}))
        if all(len(v)==NREG for v in S.values()) or T<=20: break
        T-=2
    say('threshold steps (dB, recordings per region):',steps); taken=set(sum(S.values(),[])); rows=[]
    src=lambda r:f'{RP}/va_{r.shard}.npz'
    for reg in('North','Central','South'):
        for i in S[reg]: r=M.loc[i]; rows.append(dict(part='R',file=r.file,region=r.region,prov=r.prov,spk=r.spk,g='MALE' if r.gender==1 else 'FEMALE',dur=r.dur,snr=r.snr,text=r.text,src=src(r)))
    spk=set(); q=M[M.ok&~M.index.isin(taken)].sort_values(['snr','file'],kind='stable'); k=0
    for i,r in q.iterrows():                                     # natural noise, ViMD: lowest SNR estimates among the eligible recordings not taken above, one per speaker
        if k==NNAT: break
        if r.spk in spk: continue
        spk.add(r.spk); k+=1; rows.append(dict(part='NV',file=r.file,region=r.region,prov=r.prov,spk=r.spk,g='MALE' if r.gender==1 else 'FEMALE',dur=r.dur,snr=r.snr,text=r.text,src=src(r)))
    F=pd.DataFrame(sum([json.load(open(f,encoding='utf-8')) for f in sorted(glob.glob(RP+'/fm_*.json'))],[])); U=json.loads(T500); seen=set(); k=0
    q=F[F.ok&~F.text.isin(set(U['txt']))&~F.file.isin(set(U['f']))].sort_values(['snr','file'],kind='stable')
    for i,r in q.iterrows():                                     # natural noise, FLEURS-vi training split: lowest SNR estimates, one per sentence, none of the 500 test sentences
        if k==NNAT: break
        if r.id in seen: continue
        seen.add(r.id); k+=1; rows.append(dict(part='NF',file=r.file,region='',prov='',spk='?',g=r.g,dur=r.dur,snr=r.snr,text=r.text,src=f'{DATA}/fleurs/vi_vn/audio/train/{r.file}'))
    L=pd.DataFrame(rows); L.insert(0,'key',[f'{p}_{n:03d}' for p,n in zip(L.part,L.groupby('part').cumcount())]); json.dump(L.to_dict('records'),open(RP+'/list.json','w',encoding='utf-8'),ensure_ascii=False)
    L.drop(columns='src').to_csv(OUT+'/rep_list.csv',index=False); M.drop(columns='text').to_csv(OUT+'/rep_vimd_all.csv',index=False); F.drop(columns='text').to_csv(OUT+'/rep_fleurs_all.csv',index=False)
    say('chosen:',L.groupby(['part','region']).size().to_dict(),'| final threshold',T,'dB | SNR estimate of the natural-noise sets:',{p:[round(float(v.snr.min()),1),round(float(v.snr.max()),1)] for p,v in L[L.part!='R'].groupby('part')},'| seconds of speech',L.groupby('part').dur.sum().round().to_dict())
    run(PROC,'proc',NW)
    # ---- the frozen tone classifiers, boundaries from the clean recording (part R) or the unprocessed one (natural noise)
    import pickle,torch; sys.path.insert(0,SC); import tdata; from tnet import predict; torch.set_num_threads(NW); H={};AL={};FR={}
    for g in range(NW): H.update(json.load(open(f'{RP}/zip_{g}.json',encoding='utf-8'))); AL.update(json.load(open(f'{RP}/al_{g}.json'))); FR.update(pickle.load(open(f'{RP}/fr_{g}.pkl','rb')))
    assert len(FR)==len(L) and len(H)==sum(17 if p=='R' else 4 for p in L.part),(len(FR),len(H)); T_=[]; K=[k for k in L.key if FR[k]['syl']]; nos=[k for k in L.key if not FR[k]['syl']]
    for a in range(0,len(K),60):
        Z=tdata.windows({k:FR[k] for k in K[a:a+60]}); m=pd.DataFrame(Z['meta'],columns=['key','cond','j']); m['ref']=Z['y']
        for v in 'ABC': m[v]=predict(f'{MD}/model_{v}_cw0_w128.pt',Z)
        T_.append(m); say('tone classifiers',a+len(K[a:a+60]),'of',len(K),'recordings')
    m=pd.concat(T_,ignore_index=True); m.to_csv(OUT+'/rep_tone_syllables.csv.gz',index=False)
    with open(OUT+'/rep_zip.jsonl','w',encoding='utf-8') as o:
        for k,h in H.items(): o.write(json.dumps({'k':k,'hyp':h},ensure_ascii=False)+'\n')
    json.dump(AL,open(OUT+'/rep_al.json','w')); cpu_=[l.split(':',1)[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')][:1]
    info=dict(revision=REV,threshold_steps=steps,threshold=T,chosen={k:int(v) for k,v in L.groupby('part').size().items()},by_region={f'{a}|{b}':int(n) for (a,b),n in L.groupby(['part','region']).size().items()},no_syllables=nos,clips=len(H),syllable_rows=len(m),files_identical=chk,
              vimd_records=len(M),vimd_eligible=int(M.ok.sum()),fleurs_records=len(F),fleurs_eligible=int(F.ok.sum()),shards={os.path.basename(f):h16(f) for f in SHARDS},cpu=cpu_,python=platform.python_version(),limit=LIM)
    json.dump(info,open(OUT+'/rep_info.json','w'),indent=1); c0=m[m.cond.isin(['none_99_clean','nat_99_noisy'])]
    say('tone accuracy % on the unprocessed recordings, classifier C:',{p:round(100*float((v.C==v.ref).mean()),1) for p,v in c0.groupby(c0.key.str.split('_').str[0])},'| syllables',len(c0),'| recordings without usable syllables',len(nos))
    with zipfile.ZipFile(OUT+'/rep_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
        for f in('rep_list.csv','rep_vimd_all.csv','rep_fleurs_all.csv','rep_tone_syllables.csv.gz','rep_zip.jsonl','rep_al.json','rep_info.json'): zf.write(f'{OUT}/{f}',f)
    say('packed rep_results.zip',os.path.getsize(OUT+'/rep_results.zip')//1024,'KB | clip files',len(glob.glob(OUT+'/rep_part*.npz')),'| done')

def gpu():
    AUD=[f for _,f in sorted({os.path.basename(f):f for f in find('rep_part*.npz')}.items())]; assert AUD; say('clip files',len(AUD))
    PHO=[os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')][0]; LARGE=PHO if LOCAL else 'openai/whisper-large-v3'
    if WL and not LOCAL: sh(sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"')
    json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,RP=RP,AUD=AUD,PHO=PHO,LARGE=LARGE,NW=1,LOCAL=LOCAL),open(TMP+'/cfg.json','w')); rc=run(GPUW,'gpuw',2 if WL else 1,must=[0])
    if any(rc): os.remove(RP+'/rep_whisper_large_v3.jsonl') if os.path.exists(RP+'/rep_whisper_large_v3.jsonl') else None; say('Whisper-large-v3 (secondary) failed: its transcripts are left out, PhoWhisper is complete')          # the optional run must not cost the registered one
    with zipfile.ZipFile(OUT+'/rep_asr.zip','w',zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(glob.glob(RP+'/rep_*.jsonl')): zf.write(f,os.path.basename(f))
    say('packed rep_asr.zip',os.path.getsize(OUT+'/rep_asr.zip')//1024,'KB | done')

try: (cpu if STAGE=='cpu' else gpu)()
except BaseException:
    traceback.print_exc(); say('FAILED, see above'); sys.exit(1)
