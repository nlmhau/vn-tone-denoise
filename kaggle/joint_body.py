# Kaggle GPU script for amendment 3 of docs/protocol_mechanism.md (built by kbuild_joint.py: FILES + META + TRAIN + SHA + this file).
# Inputs: datasets vn-tone-audio500 (test clips) and vn-tone-phowhisper-small; notebook outputs vn-tone-tonecnn (frozen tone classifiers) and vn-tone-mech (classifiers without enhanced speech in training). VIVOS, FLEURS, ESC-50, the enhancer and the other recognisers are downloaded.
# Four CPU workers: training mixtures, DPDFNet2, later Zipformer and tone features of the new signals. Two GPU workers: five training arms, each scored on the test clips right after training, then Whisper-large-v3.
import subprocess,sys,os,glob,json,time,zipfile,hashlib,lzma,base64,threading,shutil
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); UP=int(os.environ.get('VT_UP','1000')); BS=int(os.environ.get('VT_BS','16')); T0=time.time()
STAGE=os.environ.get('VT_STAGE',''); SHARD,SHARDS=map(int,os.environ.get('VT_SHARD','0/1').split('/')); NTR=int(os.environ.get('VT_NTR','8' if LOCAL else '0')); NW=2 if LOCAL else 4          # stage 'mix': only the training clips of one shard, saved as output; a later run takes them as input
PLAN=[[a for a in q.split(',') if a] for q in os.environ.get('VT_ARMS','ftn,jgate,jtone;fte,jfull').split(';')]          # training arms per GPU; two notebooks can share the work
SEED=int(os.environ.get('VT_SEED','0')); WL=os.environ.get('VT_LARGE','1')!='0'          # amendment 7: training runs 1 and 2, without Whisper-large-v3
PART=os.environ.get('VT_PART',''); BASE=int(os.environ.get('VT_BASE','0'))          # stage 'mix': part 0 = sentences of amendment 3, part 1 = the ones added by amendment 6, '' = all; BASE = number of the first piece
REL='https://github.com/k2-fsa/sherpa-onnx/releases/download/'; ZN='sherpa-onnx-zipformer-vi-int8-2025-04-20'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:130],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
SC=TMP+'/score'; FT=TMP+'/joint'; os.makedirs(SC,exist_ok=True); os.makedirs(FT,exist_ok=True)
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
un=lambda b:lzma.decompress(base64.b85decode(b)); open(SC+'/meta.json','wb').write(un(META)); TL=[]
for k,t,d,y in json.loads(un(TRAIN)):                           # key, text, development flag, syllables as (gap, length, tone) in ms
    e=0; S=[]
    for j in range(0,len(y),3): a=e+y[j]; e=a+y[j+1]; S.append((a/1000,e/1000,y[j+2]))
    TL.append(dict(k=k,t=t,s='dev' if d else 'train',y=S,p=f'vivos/vivos/train/waves/{k[2:].rsplit("_",1)[0]}/{k[2:]}.wav' if k[0]=='V' else f'fleurs/vi_vn/audio/{k.split("_",2)[1]}/{k.split("_",2)[2]}.wav'))
if NTR: TL=[t for t in TL if t['s']=='train' and t['y']][-(NTR-NTR//4):]+[t for t in TL if t['s']=='dev' and t['k'][0]=='V'][:2]+[t for t in TL if t['s']=='dev' and t['k'][0]=='F'][:1]+[t for t in TL if t['s']=='train' and not t['y'] and t['k'].startswith('F_train_')][:NTR//4]
json.dump(TL,open(SC+'/train.json','w',encoding='utf-8'),ensure_ascii=False); find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; PRE=len(find('mix_*.npz'))
if LOCAL: DATA=os.environ['VT_DATA']; ZF=f'{DATA}/models/{ZN}'
else:
    DATA=TMP+'/data'; ZF=f'{DATA}/models/{ZN}'
    for d in('vivos','fleurs','esc','models'): os.makedirs(f'{DATA}/{d}',exist_ok=True)
    for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    get=lambda u,f:f'curl -sfL --retry 5 -o {f} "{u}"'
    J=[get('https://huggingface.co/datasets/AILAB-VNUHCM/vivos/resolve/main/data/vivos.tar.gz',f'{DATA}/v.tgz')+f' && tar xzf {DATA}/v.tgz -C {DATA}/vivos && rm {DATA}/v.tgz',
       get('https://storage.googleapis.com/xtreme_translations/FLEURS102/vi_vn.tar.gz',f'{DATA}/f.tgz')+f' && tar xzf {DATA}/f.tgz -C {DATA}/fleurs --wildcards "*audio/test*" "*audio/train*" && rm {DATA}/f.tgz',
       get('https://codeload.github.com/karolpiczak/ESC-50/zip/refs/heads/master',f'{DATA}/e.zip')+f' && unzip -q {DATA}/e.zip "*/audio/*" "*/meta/esc50.csv" -d {DATA}/esc',
       get(REL+'speech-enhancement-models/dpdfnet2.onnx',f'{DATA}/models/dpdfnet2.onnx'), get(REL+f'asr-models/{ZN}.tar.bz2',f'{DATA}/z.tar.bz2')+f' && tar xjf {DATA}/z.tar.bz2 -C {DATA}/models',
       sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"']
    if STAGE=='mix': J=J[:4]
    elif PRE: J=J[4:5]+J[5:]*WL+[get(REL+'speech-enhancement-models/dpdfnet2.onnx',f'{DATA}/models/dpdfnet2.onnx')]          # the clips are ready made: no training recordings needed
    RC=[None]*len(J); th=[threading.Thread(target=lambda i=i:RC.__setitem__(i,sh(J[i]))) for i in range(len(J))]; [t.start() for t in th]; [t.join() for t in th]; assert not any(RC),RC
NM=PRE or NW*SHARDS
if PRE:                                                        # training clips made by earlier runs of stage 'mix'
    E_=find('enh_*.npz'); assert len(E_)==PRE and sorted(int(os.path.basename(f)[4:-4]) for f in E_)==list(range(PRE)); [os.symlink(f,f'{FT}/{os.path.basename(f)}') for f in find('mix_*.npz')+E_]
for z in find('joint_partial.zip')*(STAGE!='mix'):            # gates that an earlier run had finished before it stopped
    z=zipfile.ZipFile(z); N_=set(z.namelist())
    for a in('jgate','jtone'):
        if {f'gate_{a}.pt',f'log_{a}.json'}<=N_ and any(a in q for q in PLAN): [open(f'{FT}/{n}','wb').write(z.read(n)) for n in(f'gate_{a}.pt',f'log_{a}.json')]; say('gate taken from an earlier run:',a)
say('pieces of the training clips',NM,'ready made' if PRE else 'to be made','| stage',STAGE or 'all','shard',SHARD,'of',SHARDS)
if STAGE=='mix':
    x=h16(f'{DATA}/models/dpdfnet2.onnx')==SHA['dpdfnet2.onnx']; say('enhancer identical to the one used for the main results:',x); assert x; MD=PHO=''; NATF=['']; AUD=[]
else:
    MD=os.path.dirname(find('model_C_cw0_w128.pt')[0]); NATF=find('tone_B_nat.pt')
    if not NATF:
        for z in find('mech_models.zip'): zipfile.ZipFile(z).extractall(TMP+'/nat')
        NATF=sorted(glob.glob(TMP+'/nat/**/*tone_B_nat*.pt',recursive=True))
    PATH={**{n:f'{MD}/{n}' for n in SHA if n.startswith('model_')},**{n:f'{ZF}/{n}' for n in SHA if n.startswith(('encoder','decoder','joiner','tokens'))},'dpdfnet2.onnx':f'{DATA}/models/dpdfnet2.onnx','tone_B_nat':NATF[0]}
    chk={n:h16(PATH[n])==x for n,x in SHA.items()}; say('files identical to the ones used for the main results:',chk); assert len(chk)==9 and all(chk.values())
    AUD=[f for _,f in sorted({os.path.basename(f):f for f in find('part*.npz')}.items())]; say('audio parts',len(AUD)); assert LIM or len(AUD)==10
    PHO=[os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')][0]
json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,FT=FT,ZF=ZF,MD=MD,NAT=NATF[0],DATA=DATA,PHO=PHO,LARGE=PHO if LOCAL else 'openai/whisper-large-v3',AUD=AUD,LIM=LIM,UP=UP,BS=BS,NC=NM,OFF=SHARD*NW,PRE=PRE,STAGE=STAGE,PART=PART,BASE=BASE,PLAN=PLAN,SEED=SEED,WL=WL,LOCAL=LOCAL),open(TMP+'/cfg.json','w'))

COMMON='''
import sys,os,json,time,zlib,glob,numpy as np; C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM,FT,NP=C["LIM"],C["FT"],len(C["AUD"]); CO=[f"{a}_{b}" for a in("babble","env") for b in(0,5)]; ARMS=[a for q in C["PLAN"] for a in q if a[0]=="j"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/lock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
def put(f,**A): np.savez(f+".tmp.npz",**A); os.rename(f+".tmp.npz",f)
def wait(F):
    while not all(os.path.exists(f) for f in F):
        if glob.glob(C["TMP"]+"/failed_*"): raise SystemExit("another worker failed")
        time.sleep(3)
i16=lambda x:(np.clip(x,-1,1)*32767).astype("int16"); TR=json.load(open(C["SC"]+"/train.json"))
'''
GPU='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,torch.nn as nn,torch.nn.functional as F,transformers; transformers.logging.set_verbosity_error(); from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP; from mnet import Net; import tcommon as c
dev="cuda" if torch.cuda.is_available() else "cpu"; dt=torch.float16 if dev=="cuda" else torch.float32; UP,BS,NC=C["UP"],C["BS"],C["NC"]; N30=480000; MB=8
p=WP.from_pretrained(C["PHO"]); tok=p.tokenizer; tok.set_prefix_tokens(language="vi",task="transcribe",predict_timestamps=False); fe=p.feature_extractor; MEL=torch.tensor(np.asarray(fe.mel_filters).T,dtype=torch.float32,device=dev); WIN=torch.hann_window(400,device=dev)
stft=lambda x:torch.stft(x,400,160,window=WIN,return_complex=True); pw=lambda S:S.real**2+S.imag**2
def logmel(S): L=(MEL@pw(S)[...,:3000]).clamp(min=1e-10).log10(); L=torch.maximum(L,L.amax((1,2),keepdim=True)-8); return (L+4)/4          # same steps as the Whisper feature extractor
class Gate(nn.Module):                                          # share of the enhanced signal for each time frame and mel band; starts as the fixed 50% mix
    def __init__(s,w=96):
        super().__init__(); s.f=nn.Sequential(nn.Conv1d(160,w,5,padding=2),nn.ReLU(),nn.Conv1d(w,w,5,padding=4,dilation=2),nn.ReLU(),nn.Conv1d(w,w,5,padding=8,dilation=4),nn.ReLU()); s.o=nn.Conv1d(w,80,1); nn.init.zeros_(s.o.weight); nn.init.zeros_(s.o.bias)
        B=MEL.detach().cpu().clone(); ok=(B.sum(0)>0).nonzero()[:,0]
        for f in range(201):
            if B[:,f].sum()==0: B[:,f]=B[:,ok[(ok-f).abs().argmin()]]
        s.register_buffer("B",B/B.sum(0))
    def forward(s,Y,E):
        ly,le=[(MEL@pw(S)).clamp(min=1e-10).log10() for S in(Y,E)]; r=ly.amax((1,2),keepdim=True); q=torch.sigmoid(s.o(s.f(torch.cat([(l-r).clamp(-8,1)/4+1 for l in(ly,le)],1)))); G=torch.einsum("bmt,mf->bft",q,s.B); return G*E+(1-G)*Y,q
wave=lambda S:torch.istft(S,400,160,window=WIN,length=(S.shape[-1]-1)*160)
def pad(L):                                                      # at least 30 s; one test sentence is longer
    o=np.zeros((len(L),max(N30,-(-max(map(len,L))//160)*160)),"float32")
    for k,x in enumerate(L): o[k,:len(x)]=x
    return torch.from_numpy(o).to(dev)
# ---- training clips
wait([f"{FT}/mix_{s}.npz" for s in range(NC)]); A={}
for s in range(NC): z=np.load(f"{FT}/mix_{s}.npz"); A.update({k:z[k] for k in z.files})
KT=[r["k"] for r in TR if r["s"]=="train" and "n|"+r["k"] in A]; KD=[r["k"] for r in TR if r["s"]=="dev" and "n|"+r["k"] in A]; R={r["k"]:r for r in TR}; say("training clips",len(KT),"dev",len(KD),"hours",round(sum(len(A["n|"+k]) for k in KT)/16000/3600,2))
def need_enh():
    if any(k[0]=="e" for k in A): return
    wait([f"{FT}/enh_{s}.npz" for s in range(NC)])
    for s in range(NC): z=np.load(f"{FT}/enh_{s}.npz"); A.update({k:z[k] for k in z.files})
    say("enhanced training clips ready")
fl=lambda t,k:.5*fl("n",k)+.5*fl("e",k) if t=="m" else A[t+"|"+k].astype("float32")/32768          # m = fixed 50% mix (amendment 10)
def ids(K):
    I=[tok(R[k]["t"]+".").input_ids for k in K]; n=max(map(len,I)); X=torch.full((len(I),n),tok.eos_token_id); Y=torch.full((len(I),n),-100)
    for j,q in enumerate(I): X[j,:len(q)]=torch.tensor(q); Y[j,4:len(q)]=torch.tensor(q[4:])
    return X[:,:-1].to(dev),Y[:,1:].to(dev)
def mem2(m,f,SE):                                                # late fusion (amendment 8): both spectrograms through the encoder, a learned vector per stream, one sequence after the other
    n=len(f); h_=f.shape[1]//2; h=m.model.encoder(torch.cat([f[:,:h_],f[:,h_:]])).last_hidden_state; return torch.cat([h[:n]+SE[0].to(h.dtype),h[n:]+SE[1].to(h.dtype)],1)
def ce(m,f,K,SE=None):                                           # summed cross-entropy and number of tokens
    x,y=ids(K); o=(m(input_features=f,decoder_input_ids=x,use_cache=False) if SE is None else m(encoder_outputs=(mem2(m,f,SE),),decoder_input_ids=x,use_cache=False)).logits; return F.cross_entropy(o.float().transpose(1,2),y,ignore_index=-100,reduction="sum"),int((y>=0).sum())
# ---- tone loss: the log-mel tone classifier trained without enhanced speech, on the output waveform
z=torch.load(C["NAT"],map_location="cpu",weights_only=False); TN=Net(z["cin"],z["width"],6); TN.load_state_dict(z["state"]); TN=TN.to(dev).eval().requires_grad_(False); M40=torch.from_numpy(c.melfb()).to(dev); HN=torch.from_numpy(np.hanning(400).astype("float32")).to(dev); H=40
def tone_loss(w,K):
    XM=[];XX=[];Y=[];DU=[]
    for j,k in enumerate(K):
        S=R[k]["y"]; n=len(A["n|"+k])//160
        if not S: continue
        fr=F.pad(w[j,:len(A["n|"+k])],(120,400)).unfold(0,400,160)[:n]*HN; M=torch.log(pw(torch.fft.rfft(fr))@M40.T+1e-6); M=F.pad(M-M.mean(0),(0,0,H,H)); tt=(np.arange(-H,n+H)+.5)/100; oth=np.zeros(n+2*H,bool); val=(tt>0)&(tt<n/100)
        for a,b,_ in S: oth|=(tt>=a)&(tt<=b)
        for a,b,t in S: q=min(max(int(round((a+b)/2*100)),0),n-1); sl=slice(q,q+2*H+1); ins=(tt[sl]>=a)&(tt[sl]<=b); XM.append(M[sl]); XX.append(np.c_[ins,oth[sl]&~ins,val[sl]]); Y.append(t); DU.append(b-a)
    if not Y: return w.sum()*0,0                                 # sentences without syllable boundaries
    o=TN(torch.cat([torch.stack(XM)/3,torch.from_numpy(np.stack(XX).astype("float32")).to(dev)],2).transpose(1,2),torch.tensor(DU,dtype=torch.float32,device=dev)); return F.cross_entropy(o,torch.tensor(Y,device=dev),reduction="sum"),len(Y)
# ---- decoding of test clips, as in the main runs
def decode(m,pr,D,f):
    K=sorted(D,key=lambda q:len(D[q])); o=[]
    for a in range(0,len(K),24):
        b=K[a:a+24]; x=pr.feature_extractor([D[q].astype("float32")/32768 for q in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
        with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225)
        o+=[json.dumps({"k":q,"hyp":h},ensure_ascii=False) for q,h in zip(b,pr.batch_decode(r,skip_special_tokens=True))]
    open(f"{FT}/{f}.jsonl","w",encoding="utf-8").write(chr(10).join(o)+chr(10))
PRE4=tok("a").input_ids[:4]; GMODE=[None]; GEN=[True]
def greedy(m,mem,cache=True):                                    # greedy decoding as in generate(num_beams=1): the four prefix tokens, the suppressed tokens, stop at the end token. The decoder may read any encoder sequence
    gc=m.generation_config; sup=list(getattr(gc,"suppress_tokens",None) or getattr(m.config,"suppress_tokens",None) or []); bsp=list(getattr(gc,"begin_suppress_tokens",None) or getattr(m.config,"begin_suppress_tokens",None) or []); eos=tok.eos_token_id; n=len(mem); I=torch.tensor([PRE4]*n,device=dev); done=torch.zeros(n,dtype=torch.bool,device=dev); pk=None
    for t in range(225):
        o=m.model.decoder(input_ids=I if pk is None else I[:,-1:],encoder_hidden_states=mem,past_key_values=pk,use_cache=cache); pk=o.past_key_values if cache else None; lg=m.proj_out(o.last_hidden_state[:,-1]).float()
        if sup: lg[:,sup]=-1e9
        if t==0 and bsp: lg[:,bsp]=-1e9
        nx=lg.argmax(-1).masked_fill(done,eos); I=torch.cat([I,nx[:,None]],1); done|=nx==eos
        if bool(done.all()): break
    return I[:,4:]
def check_greedy():                                              # amendment 8: the own decoder must give the transcripts of the library routine (released model, one stream, the 200 clips of the machine check)
    D=test(0,["mix50"]); K=sorted(D,key=lambda q:len(D[q])); R1=[]; R2={True:[],False:[]}; m=released()
    for a in range(0,len(K),24):
        b=K[a:a+24]; x=p.feature_extractor([D[q].astype("float32")/32768 for q in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
        with torch.no_grad():
            R1+=p.batch_decode(m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225),skip_special_tokens=True); h=m.model.encoder(x).last_hidden_state
            for c_ in(True,False):
                try: R2[c_]+=p.batch_decode(greedy(m,h,c_),skip_special_tokens=True)
                except Exception as e: R2[c_]+=[None]*len(b); say("own decoder","with" if c_ else "without","cache failed:",repr(e)[:160]) if a==0 else None
    for c_ in(True,False):
        n=sum(u==v for u,v in zip(R1,R2[c_])); say("own greedy decoder","with" if c_ else "without","cache: same transcript as the library routine on",n,"of",len(R1),"clips")
        if n>=len(R1)-2 and GMODE[0] is None: GMODE[0]=c_
def decode2(m,pr,D,f,arm,SE):                                    # D: key -> the two signals of a clip
    K=sorted(D,key=lambda q:len(D[q][0])); o=[]
    for a in range(0,len(K),24):
        b=K[a:a+24]; x=torch.cat([pr.feature_extractor([D[q][s].astype("float32")/32768 for q in b],sampling_rate=16000,return_tensors="pt").input_features for s in(0,1)],1).to(dev,dt); r=None
        with torch.no_grad():
            if arm=="dual" and GEN[0]:
                try: r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225)
                except Exception as e: GEN[0]=False; say("the library routine refuses two spectrograms, own decoder used:",repr(e)[:200]); assert GMODE[0] is not None
            if r is None: r=greedy(m,mem2(m,x,SE) if arm=="late" else m.model.encoder(x).last_hidden_state,GMODE[0])
        o+=[json.dumps({"k":q,"hyp":h},ensure_ascii=False) for q,h in zip(b,pr.batch_decode(r,skip_special_tokens=True))]
    open(f"{FT}/{f}.jsonl","w",encoding="utf-8").write(chr(10).join(o)+chr(10))
def test(k,want):                                                # want: processings to read, as int16
    z=np.load(C["AUD"][k]); I=sorted({int(q.split("|")[0]) for q in z.files}); I=sorted(I,key=lambda i:-len(z[f"{i}|babble_0_noisy"]))[:LIM] if LIM else I; return {f"{i}|{q}":z[f"{i}|{q}"] for i in I for w in want for q in(["none_99_clean"] if w=="clean" else [f"{c_}_{w}" for c_ in CO])}
def run_gate(G,arm):
    st=[]
    for k in range(NP):
        D=test(k,["noisy","dpdfnet2"]); K=[q[:-6] for q in D if q.endswith("_noisy")]; O={}
        for a in range(0,len(K),16):
            b=K[a:a+16]
            with torch.no_grad(): S,q=G(*[stft(pad([D[x+s].astype("float32")/32767 for x in b])) for s in("_noisy","_dpdfnet2")]); w=wave(S).cpu().numpy()
            for j,x in enumerate(b): n=len(D[x+"_noisy"]); O[f"{x}_{arm}"]=i16(w[j,:n]); st.append((x,q[j,:,:n//160+1].mean(1).cpu().numpy().round(3).tolist()))
        put(f"{FT}/sig_{arm}_{k}.npz",**O)
    json.dump(st,open(f"{FT}/share_{arm}.json","w"))
rel=None
def released():
    global rel
    if rel is None: rel=WM.from_pretrained(C["PHO"],torch_dtype=dt).to(dev).eval().requires_grad_(False)
    return rel
# ---- one training arm
order=np.concatenate([np.random.default_rng(1000*C["SEED"]+s).permutation(len(KT)) for s in range(1+UP*BS//len(KT))])
def feats(arm,G,K,pos):                                          # input features of the recogniser and, for the gates, the waveform. pos: position of each clip in the batch
    if arm in("dual","late"): return torch.cat([logmel(stft(pad([fl("c" if j<BS//2 else s,k) for j,k in zip(pos,K)]))) for s in("n","e")],1),None          # two streams: a clean clip twice, or a noisy clip and its enhanced version
    kind=lambda j:"g" if arm in("jgate","jtone") else ("c" if j<BS//2 else "n") if arm=="ftn" else ("c" if j<BS//2 else "m") if arm=="ftm" else ("c" if j<BS//3 else "n" if j<BS//3+(BS-BS//3)//2 else "e") if arm=="fte" else ("c" if j<BS//2 else "g")
    t=[kind(j) for j in pos]
    if "g" not in t: return logmel(stft(pad([fl(q,k) for q,k in zip(t,K)]))),None
    Y,E=[stft(pad([fl("c" if q=="c" else s,k) for q,k in zip(t,K)])) for s in("n","e")]; S,_=G(Y,E); f=logmel(S); return f,S     # clean clips: Y = E = clean, so the gate leaves them as they are
def dev_loss(m,G,arm,SE=None):
    o={}; two_=arm in("dual","late")
    with torch.no_grad():
        for w in(["gate"] if arm in("jgate","jtone") else dict(ftn=["clean","noisy"],fte=["clean","noisy","dpdfnet2","mix50"],ftm=["clean","noisy","dpdfnet2","mix50"],jfull=["clean","noisy","gate"],dual=["clean","pair","nn"],late=["clean","pair","nn"])[arm]):
            L=[0,0,0,0]; V={"V":[0,0],"F":[0,0]}
            for K in [Q[a:a+MB] for z_ in "VF" for Q in [[k for k in KD if k[0]==z_]] for a in range(0,len(Q),MB)]:
                Y,E=[pad([fl(s,k) for k in K]) for s in("n","e" if "e|"+K[0] in A else "n")]
                if w=="gate": S,_=G(stft(Y),stft(E))
                elif two_: Cc=pad([fl("c",k) for k in K]) if w=="clean" else None; f2=torch.cat([logmel(stft(q)) for q in dict(clean=(Cc,Cc),pair=(Y,E),nn=(Y,Y))[w]],1)
                else: S=stft(dict(clean=pad([fl("c",k) for k in K]) if w=="clean" else None,noisy=Y,dpdfnet2=E,mix50=.5*Y+.5*E)[w])
                with torch.autocast(dev,dtype=torch.float16,enabled=dev=="cuda"): l,n=ce(m,(f2 if two_ else logmel(S)).to(next(m.parameters()).dtype),K,SE)
                L[0]+=l.item(); L[1]+=n; V[K[0][0]][0]+=l.item(); V[K[0][0]][1]+=n
                if w=="gate": l,n=tone_loss(wave(S),K); L[2]+=l.item(); L[3]+=n
            o[w]=dict(asr=L[0]/L[1],**(dict(tone=L[2]/L[3]) if L[3] else {}),**{n_:V[z_][0]/V[z_][1] for z_,n_ in(("V","vivos"),("F","fleurs")) if V[z_][1]})
    return o
def two(m,arm):                                                  # amendment 8: the released model becomes a two-stream model; with the same signal in both streams nothing may change
    if arm not in("dual","late"): return None
    K=KD[:2]; f1=logmel(stft(pad([fl("c",k) for k in K]))); x,_=ids(K); m.eval(); SE=None
    with torch.no_grad(): a=m(input_features=f1,decoder_input_ids=x,use_cache=False).logits
    if arm=="dual": c1=m.model.encoder.conv1; n1=nn.Conv1d(2*c1.in_channels,c1.out_channels,c1.kernel_size[0],padding=c1.padding[0]).to(dev); n1.weight.data.copy_(torch.cat([c1.weight.data,c1.weight.data],1)/2); n1.bias.data.copy_(c1.bias.data); m.model.encoder.conv1=n1
    else: SE=nn.Parameter(torch.zeros(2,m.config.d_model,device=dev))
    with torch.no_grad(): f2=torch.cat([f1,f1],1); b=(m(input_features=f2,decoder_input_ids=x,use_cache=False) if SE is None else m(encoder_outputs=(mem2(m,f2,SE),),decoder_input_ids=x,use_cache=False)).logits
    d=float((a-b).abs().max()); say(arm,"two streams with the same signal: largest difference of the logits from the single-stream model",d,"| parameters",sum(q.numel() for q in m.parameters())+(SE.numel() if SE is not None else 0)); assert d<1e-2; m.train(); return SE
MARK=[""]          # part of the file names of an arm with its own seed and number of updates
def train(arm):
    if arm=="late" and GMODE[0] is None: say("late: the own decoder does not reproduce the library routine, the arm is not trained"); json.dump(dict(arm=arm,seed=C["SEED"],skipped="own decoder differs from the library routine"),open(f"{FT}/log_{arm}{MARK[0]}.json","w")); return
    t1=time.time(); torch.manual_seed(C["SEED"]); need_enh() if arm!="ftn" else None; ft=arm in("ftn","fte","ftm","jfull","dual","late"); G=Gate().to(dev) if arm[0]=="j" else None; log=dict(arm=arm,seed=C["SEED"],dev={},loss=[]); old=not ft and os.path.exists(f"{FT}/gate_{arm}.pt")
    if G is not None and not old:                                            # at the start the gate must be the fixed mix
        K=KD[:2]; S,_=G(*[stft(pad([fl(s,k) for k in K])) for s in("n","e")]); w=wave(S)[0,:len(A["n|"+K[0]])]; d=float((w.detach()-torch.from_numpy(.5*fl("n",K[0])+.5*fl("e",K[0])).to(dev)).abs().max()); say(arm,"gate parameters",sum(q.numel() for q in G.parameters()),"| largest difference from the 50% mix before training",d); assert d<1e-3
    m=WM.from_pretrained(C["PHO"],torch_dtype=torch.float32).to(dev).train() if ft else released(); SE=two(m,arm); P=([dict(params=list(m.parameters()),lr=1e-5)] if ft else [])+([dict(params=list(G.parameters()),lr=1e-3)] if G is not None else [])+([dict(params=[SE],lr=1e-3)] if SE is not None else []); opt=torch.optim.AdamW(P,weight_decay=.01); wu=max(1,UP//10); sch=torch.optim.lr_scheduler.LambdaLR(opt,lambda u:min((u+1)/wu,max(0.,(UP-u)/(UP-wu+1)))); sc=torch.amp.GradScaler(dev,init_scale=2.**12,enabled=dev=="cuda")
    if old:                                                      # gate of an earlier run with the same seed, its development loss must be found again
        q=json.load(open(f"{FT}/log_{arm}.json")); assert q.get("seed",0)==C["SEED"] and len(q["loss"])==UP; G.load_state_dict(torch.load(f"{FT}/gate_{arm}.pt",map_location=dev,weights_only=True)); a,b=[x["gate"]["asr"] for x in(dev_loss(m,G,arm),q["dev"][str(UP)])]; say(arm,"gate of an earlier run, dev loss",round(a,4),"stored",round(b,4)); assert abs(a-b)<.003; log=q
    else: log["dev"][0]=dev_loss(m,G,arm,SE); say(arm,"dev loss before training",{k:{a:round(b,3) for a,b in v.items()} for k,v in log["dev"][0].items()})
    for u in range(0 if old else UP):
        K=[KT[j] for j in order[u*BS:(u+1)*BS]]; nt=sum(len(tok(R[k]["t"]+".").input_ids)-4 for k in K); ns=max(1,sum(len(R[k]["y"]) for k in K)); s=[0.,0.]
        mb=MB//2 if arm=="late" else MB                       # two encoder passes per clip
        for a in range(0,len(K),mb):
            b=K[a:a+mb]; f,S=feats(arm,G,b,range(a,a+len(b)))
            with torch.autocast(dev,dtype=torch.float16,enabled=ft and dev=="cuda"): l,_=ce(m,f if ft else f.to(dt),b,SE)
            l=l/nt; s[0]+=l.item()
            if arm=="jtone": lt=tone_loss(wave(S),b)[0]/ns; s[1]+=lt.item(); l=l+lt
            sc.scale(l).backward()
        sc.unscale_(opt); torch.nn.utils.clip_grad_norm_([q for r in P for q in r["params"]],1.); sc.step(opt); sc.update(); opt.zero_grad(set_to_none=True); sch.step(); log["loss"].append(s)
        if u in(9,49) or (u+1)%200==0: say(arm,"update",u+1,"loss",np.round(np.mean(log["loss"][-50:],0),3).tolist(),"s per update",round((time.time()-t1)/(u+1),2),"scale",sc.get_scale() if dev=="cuda" else 1)
        if u+1 in(UP//2,UP): log["dev"][u+1]=dev_loss(m,G,arm,SE); say(arm,"dev loss after",u+1,{k:{a:round(b,3) for a,b in v.items()} for k,v in log["dev"][u+1].items()})
    if arm=="dual": w_=m.model.encoder.conv1.weight.detach().float(); h_=w_.shape[1]//2; log["streams"]=dict(norm=[float(w_[:,:h_].norm()),float(w_[:,h_:].norm())],apart=float((w_[:,:h_]-w_[:,h_:]).norm()))
    if arm=="late": log["streams"]=dict(norm=[float(q) for q in SE.detach().float().norm(dim=1)])
    json.dump(log,open(f"{FT}/log_{arm}{MARK[0]}.json","w"))
    if G is not None: torch.save({k:v.cpu() for k,v in G.state_dict().items()},f"{FT}/gate_{arm}.pt"); run_gate(G.eval(),arm)
    if ft:
        W_={k:v.detach().half().cpu() for k,v in m.state_dict().items()}; W_.update({"stream_vectors":SE.detach().cpu()} if SE is not None else {}); torch.save(W_,f"{C['OUT']}/model_{arm}{MARK[0]}.pt"); del W_          # kept for later tests on other recordings, half precision as used for decoding
        m=m.eval().to(dt); SH=SE.detach().to(dt) if SE is not None else None
        for k in range(NP) if arm in("dual","late") else []:      # amendment 8: clean speech in both streams; (noisy, DPDFNet2); and (noisy, noisy) to see whether the second stream is used
            D=test(k,["clean","noisy","dpdfnet2"]); D2={q:(v,v) for q,v in D.items() if q.endswith("_clean")}
            for q in [q[:-6] for q in D if q.endswith("_noisy")]: D2[q+"_pair"]=(D[q+"_noisy"],D[q+"_dpdfnet2"]); D2[q+"_nn"]=(D[q+"_noisy"],D[q+"_noisy"])
            decode2(m,p,D2,f"own_{arm}{MARK[0]}_{k}",arm,SH)
        if arm in("dual","late"): log["decoder"]="library routine" if arm=="dual" and GEN[0] else "own greedy decoder "+("with" if GMODE[0] else "without")+" cache"; json.dump(log,open(f"{FT}/log_{arm}{MARK[0]}.json","w"))
        for k in [] if arm in("dual","late") else range(NP): D=test(k,["clean","noisy"]+(["dpdfnet2","mix50"] if arm!="jfull" else [])); D.update({q:v for q,v in np.load(f"{FT}/sig_{arm}_{k}.npz").items()} if arm=="jfull" else {}); decode(m,p,D,f"own_{arm}{MARK[0]}_{k}")
        del m,opt; torch.cuda.empty_cache() if dev=="cuda" else None
    if G is not None:
        for k in range(NP): decode(released(),p,dict(np.load(f"{FT}/sig_{arm}_{k}.npz")),f"pho_{arm}_{k}")
    say(arm,"trained and scored in",round(time.time()-t1),"s")
try:
    K=KT[:2]; f1=logmel(stft(pad([fl("n",k) for k in K]))).cpu(); f2=fe([fl("n",k) for k in K],sampling_rate=16000,return_tensors="pt").input_features; say("log-mel against the Whisper extractor, largest difference",float((f1-f2).abs().max())); assert float((f1-f2).abs().max())<.02
    if g==0: decode(released(),p,test(0,["mix50"]),"chk_0")
    if any(a in("dual","late") for a in(C["PLAN"][g] if not C["LOCAL"] else sum(C["PLAN"],[]))): check_greedy()
    for q_ in C["PLAN"][g] if not C["LOCAL"] else sum(C["PLAN"],[]):
        arm,*w_=q_.split("@")
        if w_: C["SEED"],UP=map(int,w_); order=np.concatenate([np.random.default_rng(1000*C["SEED"]+s).permutation(len(KT)) for s in range(1+UP*BS//len(KT))]); MARK[0]=f"_s{C['SEED']}_u{UP}"; say(arm,"seed",C["SEED"],"updates",UP)
        train(arm)
    rel=None; A.clear(); torch.cuda.empty_cache() if dev=="cuda" else None; LG=[a for a in("jgate","jtone") if a in ARMS and C["WL"]]
    if LG: pl=WP.from_pretrained(C["LARGE"]); ml=WM.from_pretrained(C["LARGE"],torch_dtype=dt).to(dev).eval()
    for arm in LG:
        wait([f"{FT}/sig_{arm}_{k}.npz" for k in range(NP)])
        for k in range(NP):
            if claim(f"large_{arm}_{k}"): decode(ml,pl,dict(np.load(f"{FT}/sig_{arm}_{k}.npz")),f"large_{arm}_{k}")
        say("Whisper-large-v3",arm,"done")
except BaseException: open(f"{C['TMP']}/failed_gpu{g}","w").close(); raise
'''
CPU='TAG="cpu"'+COMMON+'''
import sherpa_onnx as so,tcommon as c,tdata,pandas as pd,soundfile as sf,torch; from mnet import Net; torch.set_num_threads(1); DA=C["DATA"]
class JNoise:                                                    # noise for training: other ESC-50 classes than in the test, and talkers from VIVOS recordings that are not training sentences (the test babble is FLEURS)
    def __init__(s):
        e=pd.read_csv(glob.glob(DA+"/esc/*/meta/esc50.csv")[0]); s.d=glob.glob(DA+"/esc/*/audio")[0]; s.e=e[~e.category.isin(c.ENV)].sort_values("filename"); s.cl=sorted(s.e.category.unique()); used={r["p"] for r in TR}; sp={r["p"].split("/")[-2] for r in TR if r["s"]=="train" and r["p"].startswith("vivos")}
        s.b=sorted(q for q in glob.glob(DA+"/vivos/vivos/train/waves/*/*.wav") if q[len(DA)+1:] not in used and q.split("/")[-2] in sp); s.ok={}
    def full(s,f):                                               # recordings with sound throughout: 90% of 50 ms frames within 40 dB of the loudest
        if f not in s.ok: y=c.load(f"{s.d}/{f}"); L=800; q=10*np.log10((y[:len(y)//L*L].reshape(-1,L)**2).mean(1)+1e-12); s.ok[f]=bool((q>q.max()-40).mean()>=.9)
        return s.ok[f]
    def __call__(s,kind,n,rng):
        if kind=="babble":
            o=np.zeros(n,"float32")
            for q in rng.choice(s.b,6,replace=False): y=c.load(q); y=y/(np.sqrt((y**2).mean())+1e-9); o+=np.resize(np.roll(y,rng.integers(len(y))),n)
            return o
        while True:
            q=[f for f in s.e[s.e.category==rng.choice(s.cl)].filename.values if s.full(f)]
            if q: break
        P=[];L=0
        for f in rng.permutation(q):
            y=c.load(f"{s.d}/{f}"); P.append(y/np.sqrt((y**2).mean())); L+=len(y)
            if L>=n: break
        return np.resize(np.concatenate(P),n)
def main():
    if not C["PRE"]: clips()
    if C["STAGE"]!="mix": score()
def clips():
    t1=time.time(); N=JNoise(); M={}; me=C["OFF"]+g; SEL=[r for r in TR if C["PART"] in("",str(int(r["k"].startswith("F_train_"))))]; mine=[r for n,r in enumerate(SEL) if n%C["NC"]==me]; me+=C["BASE"]; say("noise recordings: talkers",len(N.b),"other classes",len(N.cl))
    for r in mine:
        x=c.load(DA+"/"+r["p"]); x=x/(np.abs(x).max()+1e-9)*.5
        if len(x)>20*16000: continue
        rng=np.random.default_rng(zlib.crc32(("joint"+r["k"]).encode())); kind=str(rng.choice(["env","babble"])); snr=int(rng.choice([0,5])); z=N(kind,len(x),rng); y=x+z*np.sqrt((x**2).mean()/(z**2).mean())*10**(-snr/20); M["c|"+r["k"]]=i16(x); M["n|"+r["k"]]=i16(y/max(1,np.abs(y).max()))
    put(f"{FT}/mix_{me}.npz",**M); say("mixtures",len(M)//2,round(time.time()-t1),"s")
    q=so.OfflineSpeechDenoiserModelConfig(num_threads=1); q.dpdfnet.model=DA+"/models/dpdfnet2.onnx"; E=object.__new__(c.Enh); E.D={"dpdfnet2":so.OfflineSpeechDenoiser(so.OfflineSpeechDenoiserConfig(model=q))}; O={}; K=[k for k in M if k[0]=="n"]
    for n,k in enumerate(K):
        O["e|"+k[2:]]=i16(E("dpdfnet2",M[k].astype("float32")/32767))
        if (n+1)%100==0: say("enhanced",n+1,"of",len(K),round(time.time()-t1),"s")
        if glob.glob(C["TMP"]+"/failed_*"): raise SystemExit("another worker failed")
    put(f"{FT}/enh_{me}.npz",**O); say("enhanced",len(O),round(time.time()-t1),"s")
def score():
    ZF=C["ZF"]; ME=json.load(open(C["SC"]+"/meta.json")); G=ME["g"]; Z=so.OfflineRecognizer.from_transducer(encoder=ZF+"/encoder-epoch-12-avg-8.int8.onnx",decoder=ZF+"/decoder-epoch-12-avg-8.onnx",joiner=ZF+"/joiner-epoch-12-avg-8.int8.onnx",tokens=ZF+"/tokens.txt",num_threads=1); nets={}
    def asr(x): st=Z.create_stream(); st.accept_waveform(16000,x); Z.decode_stream(st); return st.result.text
    for v in "ABC": m=torch.load(f"{C['MD']}/model_{v}_cw0_w128.pt",map_location="cpu",weights_only=True); net=Net(m["cin"],m["width"],6); net.load_state_dict(m["state"]); nets[v]=net.eval()
    left=[(a,k) for a in ARMS for k in range(NP)]
    while left:
        J=[j for j in left if os.path.exists(f"{FT}/sig_{j[0]}_{j[1]}.npz")]
        if not J:
            if glob.glob(C["TMP"]+"/failed_*"): raise SystemExit("another worker failed")
            time.sleep(3); continue
        a,k=J[0]; left.remove(J[0])
        if not claim(f"cpu_{a}_{k}"): continue
        t2=time.time(); D={q:v.astype("float32")/32767 for q,v in np.load(f"{FT}/sig_{a}_{k}.npz").items()}; open(f"{FT}/zip_{a}_{k}.jsonl","w",encoding="utf-8").write("".join(json.dumps({"k":q,"hyp":asr(x)},ensure_ascii=False)+chr(10) for q,x in D.items())); X={}
        for q,x in D.items():
            i,cd=q.split("|"); i=int(i); S=[(float(s),float(e),t) for s,e,t in ME["syl"].get(str(i),[])]
            if S: X.setdefault(i,dict(syl=S,cond={}))["cond"][cd]=c.frames(x,G[i])
        W=tdata.windows(X); P=torch.from_numpy(W["P"].astype("float32")); M=torch.from_numpy(W["M"].astype("float32"))/3; XX=torch.from_numpy(W["X"].astype("float32")); du=torch.from_numpy(W["dur"]); pr=[]
        with torch.no_grad():
            for v in "ABC": I=torch.cat(([P] if v in "AC" else [])+([M] if v in "BC" else [])+[XX],2).transpose(1,2); pr.append(torch.cat([nets[v](I[s:s+2048],du[s:s+2048]) for s in range(0,len(I),2048)]).argmax(1).numpy())
        np.savez_compressed(f"{FT}/tone_{a}_{k}.npz",i=np.array([m[0] for m in W["meta"]]),cond=np.array([m[1] for m in W["meta"]]),j=np.array([m[2] for m in W["meta"]]),ref=W["y"],pred=np.stack(pr,1).astype("int8")); say("Zipformer and tone",a,"part",k,len(D),"clips",round(time.time()-t2),"s")
try: main()
except BaseException: open(f"{C['TMP']}/failed_cpu{g}","w").close(); raise
'''
for n,t in(('gpu',GPU),('cpu',CPU)): open(f'{TMP}/{n}.py','w').write(t)
import torch,importlib.metadata as im_
for n_ in('torch','transformers','numpy'):
    try: say('version',n_,im_.version(n_))
    except Exception as e_: say('version',n_,'not found',type(e_).__name__)
NG=1 if LOCAL else torch.cuda.device_count(); say('gpu workers',NG); assert LOCAL or NG==2 or STAGE=='mix'; env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True') if not LOCAL else dict(os.environ)
q=[subprocess.Popen([sys.executable,f'{TMP}/{n}.py',TMP+'/cfg.json',str(g)],env=env) for n,k in(('gpu',0 if STAGE=='mix' else NG),('cpu',NW)) for g in range(k)]
ALONE=bool(PRE) and STAGE!='mix' and not any(a[0]=='j' for p_ in PLAN for a in p_)          # ready-made clips and no gate arm: no worker waits for another one, so a failed arm must not stop the other
while any(x.poll() is None for x in q):
    if time.time()-T0>float(os.environ.get('VT_HOURS','11'))*3600: say('time limit, the finished parts are packed'); [x.terminate() for x in q if x.poll() is None]; break
    if any(x.poll() for x in q) and not ALONE: time.sleep(20); [x.terminate() for x in q if x.poll() is None]; break
    time.sleep(3)
rc=[x.wait() for x in q]; say('exit codes',rc); bad=any(rc)
if STAGE=='mix':
    for f in sorted(glob.glob(FT+'/mix_*.npz')+glob.glob(FT+'/enh_*.npz')): shutil.copy(f,OUT); say('saved',os.path.basename(f),os.path.getsize(f)//2**20,'MB')
    assert not bad
else:                                                           # after a failure the finished parts are kept and the run ends normally, because Kaggle drops the output of a failed run
    n=OUT+('/joint_partial.zip' if bad else '/joint_results.zip')
    with zipfile.ZipFile(n,'w',zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(glob.glob(FT+'/*')):
            if not os.path.basename(f).startswith(('mix_','enh_','sig_')): zf.write(f,os.path.basename(f))
    say('packed',os.path.basename(n),os.path.getsize(n)//1024,'KB |','FAILED, see above' if bad else 'done')
