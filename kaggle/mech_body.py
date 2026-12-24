# Kaggle GPU script for docs/protocol_mechanism.md (built by kbuild_mech.py: FILES + META + SEG + SHA + this file).
# Inputs: datasets vn-tone-tonefeat (training features), vn-tone-audio500 (test clips), vn-tone-phowhisper-small;
#         notebook outputs vn-tone-hc500 (HarmoChrono clips, alignments), vn-tone-align500 (alignments), vn-tone-tonecnn (frozen tone classifiers).
# Two GPU workers train the 15 classifiers, then decode PhoWhisper; four CPU workers compute features, zipformer transcripts for the 25%/75% mixes, STOI and PESQ.
import subprocess,sys,os,glob,json,time,zipfile,zlib,base64,hashlib
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); T0=time.time()
ZURL='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
SC=TMP+'/score'; FT=TMP+'/feat'; os.makedirs(SC,exist_ok=True); os.makedirs(FT,exist_ok=True)
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
open(SC+'/meta.json','w',encoding='utf-8').write(META); open(SC+'/seg.json','wb').write(zlib.decompress(base64.b85decode(SEG)))
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True))
if LOCAL: ZF=os.environ['VT_ZF']
else:
    for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4','pystoi','pesq'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    import urllib.request,tarfile; urllib.request.urlretrieve(ZURL,TMP+'/z.tar.bz2'); tarfile.open(TMP+'/z.tar.bz2').extractall(TMP+'/zf'); ZF=os.path.dirname(glob.glob(TMP+'/zf/**/tokens.txt',recursive=True)[0])
MD=os.path.dirname(find('model_C_cw0_w128.pt')[0]); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
chk={n:h16(d+'/'+n)==x for d in(MD,ZF) for n,x in SHA.items() if os.path.exists(d+'/'+n)}; say('files identical to the ones used for the main results:',chk); assert len(chk)==len(SHA) and all(chk.values())
AUD=sorted({os.path.basename(f):f for f in find('part*.npz')}.items()); HCF=sorted({os.path.basename(f):f for f in find('hc_part*.npz')}.items()); say('audio parts',len(AUD),'hc parts',len(HCF)); assert LIM or len(AUD)==len(HCF)==10
PHO=[os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')]; PHO=PHO[0] if PHO else ''; say('PhoWhisper',PHO or 'not attached')
json.dump(dict(IN=IN,OUT=OUT,TMP=TMP,SC=SC,FT=FT,ZF=ZF,MD=MD,PHO=PHO,AUD=[f for _,f in AUD],HCF=[f for _,f in HCF],LIM=LIM,LOCAL=LOCAL,FRAMES=find('frames.npz')[0]),open(TMP+'/cfg.json','w'))

COMMON='''
import sys,os,json,glob,time; C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM=C["LIM"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/lock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
'''
TRAIN='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import numpy as np,torch,torch.nn as nn; dev="cuda" if torch.cuda.is_available() else "cpu"
from seglab import seg; from mnet import Net
Z=np.load(C["FRAMES"]); meta=json.load(open(C["FRAMES"].replace("frames.npz","meta.json"))); P,M,idx,syl=Z["P"],Z["M"],Z["idx"],Z["syl"]; utt=meta["utt"]; H=40; PADP=np.array([0,0,0,-3,-1],"float16")
base=json.load(open(C["SC"]+"/seg.json"))["tr"].split(" "); assert len(base)==len(syl); lab=[seg(b) for b in base]; CL={"tone":list(range(6))}; Yg={"tone":syl[:,3].astype(int)}
trs=np.array([utt[int(u)][1]=="train" for u in syl[:,0]])
for k,nm in enumerate(("onset","vowel","coda")): CL[nm]=sorted({z[k] for z,t in zip(lab,trs) if t}); D={c:i for i,c in enumerate(CL[nm])}; Yg[nm]=np.array([D.get(z[k],-1) for z in lab])
if g==0: json.dump(CL,open(C["OUT"]+"/classes.json","w"),ensure_ascii=False)
S={}
for n,(u,a,b,t) in enumerate(syl): S.setdefault(int(u),[]).append((a,b,n))
def windows(split,lim=0):
    XP=[];XM=[];XX=[];N=[];DU=[];me=[]; seen=set()
    for u,c,off,n in idx:
        if utt[u][1]!=split or u not in S: continue
        if lim and u not in seen and len(seen)>=lim: continue
        seen.add(u); p=P[off:off+n]; m=M[off:off+n]; Pp=np.concatenate([np.tile(PADP,(H,1)),p,np.tile(PADP,(H,1))]); Mp=np.pad(m,((H,H),(0,0))); tt=(np.arange(-H,n+H)+.5)/100; oth=np.zeros(n+2*H,bool); val=(tt>0)&(tt<n/100)
        for a,b,_ in S[u]: oth|=(tt>=a)&(tt<=b)
        for j,(a,b,q) in enumerate(S[u]):
            ce=min(max(int(round((a+b)/2*100)),0),n-1); sl=slice(ce,ce+2*H+1); ins=(tt[sl]>=a)&(tt[sl]<=b)
            XP.append(Pp[sl]); XM.append(Mp[sl]); XX.append(np.c_[ins,oth[sl]&~ins,val[sl]]); N.append(q); DU.append(b-a); me.append((int(u),int(c),j))
    return dict(P=torch.from_numpy(np.stack(XP)).to(dev),M=torch.from_numpy(np.stack(XM)).to(dev),X=torch.from_numpy(np.stack(XX).astype("float16")).to(dev),n=np.array(N),dur=torch.tensor(DU,dtype=torch.float32).to(dev),meta=np.array(me))
TR=windows("train",60 if LIM else 0); DV=windows("dev",20 if LIM else 0); dm=DV["meta"]; cT=TR["meta"][:,1]; say("train syll",len(cT),"of them clean/noisy/gtcrn/dpdfnet2",np.bincount(cT,minlength=4).tolist(),"dev syll",len(dm))
def inp(Zs,i,var):
    L=[]
    if var in "AC": L.append(Zs["P"][i].float())
    if var in "BC": L.append(Zs["M"][i].float()/3)
    L.append(Zs["X"][i].float()); return torch.cat(L,2).transpose(1,2),Zs["dur"][i]
def prob(net,Zs,var):
    net.eval(); o=[]; n=len(Zs["dur"])
    with torch.no_grad():
        for i in range(0,n,4096): o.append(torch.softmax(net(*inp(Zs,torch.arange(i,min(i+4096,n),device=dev),var)),1))
    return torch.cat(o).cpu().numpy()
CFG=[(t,v,r) for t,v,r in [("tone",v,"nat") for v in "CBA"]+[(t,v,r) for v in "BC" for t in("onset","vowel","coda") for r in("nat","multi")]]
EP=1 if LIM else 15; BS=256; LOG=[]
for t,v,r in CFG:
    tag=f"{t}_{v}_{r}"
    if not claim(tag): continue
    sel=np.flatnonzero((cT<2) if r=="nat" else (cT<9)); y=torch.from_numpy(Yg[t][TR["n"]]).to(dev); assert int(y.min())>=0; ST=torch.from_numpy(sel).to(dev); n=len(sel); K=len(CL[t])
    torch.manual_seed(0); np.random.seed(0); cin=(5 if v in "AC" else 0)+(40 if v in "BC" else 0)+3; net=Net(cin,128,K).to(dev); t1=time.time(); lossf=nn.CrossEntropyLoss(label_smoothing=.05); opt=torch.optim.AdamW(net.parameters(),2e-3,weight_decay=1e-2); sched=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=EP*(n//BS))
    for ep in range(EP):
        net.train(); p=ST[torch.randperm(n,device=dev)]
        for i in range(0,n-BS+1,BS):
            j=p[i:i+BS]; x,du=inp(TR,j,v)
            if v in "AC": x[:,0]+=.1*torch.randn(len(j),1,device=dev)
            loss=lossf(net(x,du),y[j]); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    q=prob(net,DV,v); yd=Yg[t][DV["n"]]; ok=q.argmax(1)==yd; a={c:float(100*ok[dm[:,1]==k].mean()) for k,c in enumerate(meta["conds"])}; a.update(tag=tag,target=t,var=v,regime=r,classes=K,train=n,seconds=round(time.time()-t1)); LOG.append(a); say(tag,{c:round(a[c],1) for c in meta["conds"]},"train",n,a["seconds"],"s")
    torch.save(dict(state={k:x.cpu() for k,x in net.state_dict().items()},var=v,width=128,cin=cin,classes=K,target=t,regime=r),f"{C['OUT']}/mech_{tag}.pt"); np.savez_compressed(f"{C['TMP']}/dev_{tag}.npz",pred=q.argmax(1).astype("int16"),**({"prob":q.astype("float16")} if t=="tone" else {}))
json.dump(LOG,open(f"{C['TMP']}/devlog_{g}.json","w"))
if g==0:   # frozen tone classifiers on the development set, for the dual-view check
    F={}
    for v in "ABC": m=torch.load(f"{C['MD']}/model_{v}_cw0_w128.pt",map_location=dev,weights_only=True); net=Net(m["cin"],m["width"],6).to(dev); net.load_state_dict(m["state"]); F["prob_"+v]=prob(net,DV,v).astype("float16")
    np.savez_compressed(C["OUT"]+"/mech_dev.npz",meta=dm.astype("int32"),tone=Yg["tone"][DV["n"]].astype("int8"),onset=Yg["onset"][DV["n"]].astype("int16"),vowel=Yg["vowel"][DV["n"]].astype("int16"),coda=Yg["coda"][DV["n"]].astype("int16"),**F)
del TR,DV,Z,P,M
if dev=="cuda": torch.cuda.empty_cache()
# PhoWhisper-small, same decoding as in hc500: batches of 24 sorted by length, greedy, half precision
if C["PHO"]:
    from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP
    p=WP.from_pretrained(C["PHO"]); m=WM.from_pretrained(C["PHO"],torch_dtype=torch.float16 if dev=="cuda" else torch.float32).to(dev).eval(); o=open(f"{C['TMP']}/pho_{g}.jsonl","w"); c=0; t1=time.time()
    for f in C["AUD"]:
        if not claim("pho_"+os.path.basename(f)): continue
        z=np.load(f); D={k:z[k].astype("float32") for k in (z.files[:17] if LIM else z.files)}
        for k in [k for k in D if k.endswith("_noisy")]:
            e=D[k[:-5]+"dpdfnet2"]; D[k[:-5]+"mix25"]=.25*e+.75*D[k]; D[k[:-5]+"mix75"]=.75*e+.25*D[k]
        K=sorted(D,key=lambda k:len(D[k]))
        for a in range(0,len(K),24):
            b=K[a:a+24]; x=p.feature_extractor([D[k]/32768 for k in b],sampling_rate=16000,return_tensors="pt").input_features.to(dev,m.dtype)
            with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=225)
            for k,h in zip(b,p.batch_decode(r,skip_special_tokens=True)): o.write(json.dumps({"k":k,"hyp":h},ensure_ascii=False)+chr(10)); c+=1
        o.flush(); say("PhoWhisper",os.path.basename(f),c,"clips",round(time.time()-t1),"s")
    o.close()
say("finished",round(time.time()-T0),"s")
'''
CPU='TAG="cpu"'+COMMON+'''
import numpy as np,sherpa_onnx as s,tcommon as c; ZF=C["ZF"]; G=json.load(open(C["SC"]+"/meta.json"))["g"]
R=s.OfflineRecognizer.from_transducer(encoder=ZF+"/encoder-epoch-12-avg-8.int8.onnx",decoder=ZF+"/decoder-epoch-12-avg-8.onnx",joiner=ZF+"/joiner-epoch-12-avg-8.int8.onnx",tokens=ZF+"/tokens.txt",num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
n=0
for f in C["HCF"]+C["AUD"]:                                    # features, and zipformer on the 25% and 75% mixes
    b=os.path.basename(f)[:-4]
    if not claim("ft_"+b): continue
    z=np.load(f); A={}; T={}; KS=z.files[:17] if LIM else z.files
    for k in KS:
        i=int(k.split("|")[0]); y=z[k].astype("float32")/32767; A[k+"|P"],A[k+"|M"]=c.frames(y,G[i]); n+=1
        if k.endswith("_noisy"):
            e=z[k[:-5]+"dpdfnet2"].astype("float32")/32767
            for w in(25,75): q=k[:-5]+f"mix{w}"; x=(w/100*e+(1-w/100)*y).astype("float32"); A[q+"|P"],A[q+"|M"]=c.frames(x,G[i]); T[q]=asr(x); n+=1
    np.savez(f"{C['FT']}/tmp_{b}.npz",**A); os.rename(f"{C['FT']}/tmp_{b}.npz",f"{C['FT']}/{b}.npz")
    if T: json.dump(T,open(f"{C['TMP']}/zipmix_{b}.json","w"),ensure_ascii=False)
    say(b,n,"clips",round(time.time()-T0),"s")
try:                                                          # STOI and wide-band PESQ of the HarmoChrono clips, reference = clean recording
    from pystoi import stoi; from pesq import pesq
    for f in C["HCF"]:
        b=os.path.basename(f)[:-4]
        if not claim("q_"+b): continue
        z=np.load(f); r=np.load([a for a in C["AUD"] if os.path.basename(a)==b[3:]+".npz"][0]); Q={}
        for k in (z.files[:8] if LIM else z.files):
            x=r[k.split("|")[0]+"|none_99_clean"].astype("float32")/32767; y=z[k].astype("float32")/32767; v=[float(stoi(x,y,16000)),None]
            try: v[1]=float(pesq(16000,x,y,"wb"))
            except Exception: pass
            Q[k]=v
        json.dump(Q,open(f"{C['TMP']}/qual_{b}.json","w")); say("quality",b,round(time.time()-T0),"s")
except Exception as e: say("quality skipped",repr(e)[:300])
'''
open(TMP+'/tr.py','w').write(TRAIN); open(TMP+'/cp.py','w').write(CPU)
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); say('gpu workers',NG); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
q=[subprocess.Popen([sys.executable,TMP+'/tr.py',TMP+'/cfg.json',str(g)],env=env) for g in range(NG)]+[subprocess.Popen([sys.executable,TMP+'/cp.py',TMP+'/cfg.json',str(g)],env=env) for g in range(4)]
rc=[x.wait() for x in q]; say('worker exit codes',rc); assert not any(rc)

# ---------- score the 500 sentences once with every model
sys.path.insert(0,SC); import re,unicodedata as u,numpy as np,tcommon as c,tdata; from seglab import seg; from mnet import Net
dev='cuda' if torch.cuda.is_available() else 'cpu'; ME=json.load(open(SC+'/meta.json')); TE=json.load(open(SC+'/seg.json'))['te']; CL=json.load(open(OUT+'/classes.json')); cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
AL={}
for f in find('al_own.json')+find('al_hc_*.json'): AL.update(json.load(open(f)))
MO=[]
for v in 'ABC': MO.append((f'tone_{v}_frozen',torch.load(f'{MD}/model_{v}_cw0_w128.pt',map_location=dev,weights_only=True)))
for f in sorted(glob.glob(OUT+'/mech_*_*_*.pt')): MO.append((os.path.basename(f)[5:-3],torch.load(f,map_location=dev,weights_only=True)))
nets=[]
for n,m in MO: net=Net(m['cin'],m['width'],m.get('classes',6)).to(dev); net.load_state_dict(m['state']); net.eval(); nets.append((n,m['var'],net))
say('models',[n for n,_,_ in nets]); PT=[n for n,_,_ in nets if n.startswith('tone_')]
IX={k:{x:i for i,x in enumerate(CL[k])} for k in('onset','vowel','coda')}; row=[];PRED={'clean':[],'own':[]};PROB={'clean':[],'own':[]}; CN=[]; fail=[]
def run(Z):
    X={}; pr=[];pp=[]; T=lambda a:torch.from_numpy(np.ascontiguousarray(a)).to(dev).float()
    n=len(Z['y']); out={k:[] for k,_,_ in nets}
    for i in range(0,n,4096):
        s=slice(i,i+4096); P=T(Z['P'][s]); M=T(Z['M'][s])/3; Xx=T(Z['X'][s]); du=T(Z['dur'][s]); I={v:torch.cat(([P] if v in 'AC' else [])+([M] if v in 'BC' else [])+[Xx],2).transpose(1,2) for v in 'ABC'}
        with torch.no_grad():
            for k,v,net in nets: out[k].append(torch.softmax(net(I[v],du),1).cpu().numpy())
    out={k:np.concatenate(v) for k,v in out.items()}; return np.stack([out[k].argmax(1) for k,_,_ in nets],1).astype('int16'),np.stack([out[k] for k in PT],1).astype('float16')
for f in sorted(glob.glob(FT+'/part*.npz')):
    b=os.path.basename(f); F={}
    for z in(np.load(f),np.load(FT+'/hc_'+b)):
        for k in z.files:
            if k.endswith('|P'): i,cd,_=k.split('|'); F.setdefault(int(i),{})[cd]=(z[k],z[k[:-1]+'M'])
    D={};D2={}
    for i,cd in F.items():
        S0=[(float(a),float(e),t) for a,e,t in ME['syl'].get(str(i),[])]
        if not S0: continue
        ws=cl(ME['txt'][i]).split(); D[i]=dict(syl=S0,cond=cd)
        for cond,fr in cd.items():
            if cond.endswith(('mix25','mix75')): S=S0; fail.append(f'{i}|{cond}') if False else None
            else:
                a=AL.get(f'{i}|{cond}'); S=c.syllables(dict(words=ws,al=a['al'])) if a else None
                if S is None or len(S)!=len(S0) or any(x[2]!=y[2] for x,y in zip(S,S0)): fail.append(f'{i}|{cond}'); S=S0
            D2[(i,cond)]=dict(syl=S,cond={cond:fr})
    if not D: continue
    Z=tdata.windows(D); r1=[(i,cond,j) for i,cond,j in Z['meta']]; y1=Z['y']; pc=run(Z); del Z; Z=tdata.windows(D2); r2=[(k[0],cond,j) for k,cond,j in Z['meta']]; po=run(Z); assert r1==r2; del Z
    for i,cond,j in r1:
        if cond not in CN: CN.append(cond)
    for (i,cond,j),t in zip(r1,y1): o,v,k=seg(TE[str(i)].split(' ')[j]); row.append((i,CN.index(cond),j,t,IX['onset'].get(o,-1),IX['vowel'].get(v,-1),IX['coda'].get(k,-1)))
    PRED['clean'].append(pc[0]); PROB['clean'].append(pc[1]); PRED['own'].append(po[0]); PROB['own'].append(po[1]); say('scored',b,len(row),'syllable rows')
row=np.array(row,'int16'); PRED={k:np.concatenate(v) for k,v in PRED.items()}; PROB={k:np.concatenate(v) for k,v in PROB.items()}; names=[n for n,_,_ in nets]
np.savez_compressed(OUT+'/mech_pred.npz',row=row,conds=np.array(CN),names=np.array(names),tone_names=np.array(PT),pred_clean=PRED['clean'],pred_own=PRED['own'],prob_clean=PROB['clean'],prob_own=PROB['own'],fail=np.array(fail or ['']))
say('rows',row.shape,'unusable own alignments',len(fail),fail[:5]); LAB=dict(tone=3,onset=4,vowel=5,coda=6); pc=np.array([x.split('_')[2] for x in CN])[row[:,1]]; nz=np.array([x.split('_')[0] for x in CN])[row[:,1]]
for m,n in enumerate(names):   # short overview only; the tests are run from the saved predictions
    ok=PRED['clean'][:,m]==row[:,LAB[n.split('_')[0]]]; print(f'{n:18s}','clean',round(100*ok[pc=='clean'].mean(),1),'| noise pooled:',{p:round(float(100*ok[(pc==p)&(nz!='none')].mean()),1) for p in('noisy','gtcrn','dpdfnet2','hc','mix25','mix50','mix75','mix50hc') if ((pc==p)&(nz!='none')).any()},flush=True)
L=[]; [L.extend(json.load(open(f))) for f in glob.glob(TMP+'/devlog_*.json')]; json.dump(L,open(OUT+'/mech_devlog.json','w')); Q={}; [Q.update(json.load(open(f))) for f in glob.glob(TMP+'/qual_*.json')]; json.dump(Q,open(OUT+'/mech_quality_hc.json','w'))
with open(OUT+'/mech_zip_mix.jsonl','w',encoding='utf-8') as o:
    for f in sorted(glob.glob(TMP+'/zipmix_*.json')):
        for k,h in json.load(open(f)).items(): o.write(json.dumps({'k':k,'hyp':h},ensure_ascii=False)+'\n')
with open(OUT+'/mech_pho_fp16.jsonl','w',encoding='utf-8') as o:
    for f in sorted(glob.glob(TMP+'/pho_*.jsonl')): o.write(open(f,encoding='utf-8').read())
dv={}
for f in glob.glob(TMP+'/dev_*.npz'):
    z=np.load(f); [dv.__setitem__(os.path.basename(f)[4:-4]+'|'+k,z[k]) for k in z.files]
np.savez_compressed(OUT+'/mech_devpred.npz',**dv)
with zipfile.ZipFile(OUT+'/mech_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(OUT+'/mech_*.npz')+glob.glob(OUT+'/mech_*.json*')+[OUT+'/classes.json']): zf.write(f,os.path.basename(f))
with zipfile.ZipFile(OUT+'/mech_models.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(OUT+'/mech_*.pt')): zf.write(f,os.path.basename(f))
for f in glob.glob(OUT+'/mech_*.pt'): os.remove(f)
say('packed',os.path.getsize(OUT+'/mech_results.zip')//1024,'KB results,',os.path.getsize(OUT+'/mech_models.zip')//1024,'KB models | quality',len(Q),'| done')
