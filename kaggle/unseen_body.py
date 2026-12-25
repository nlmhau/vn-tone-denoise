# Kaggle GPU script for parts C and D of docs/protocol_intervention.md (built by kbuild_unseen.py: FILES + META + SEG + SHA + this file).
# D: the classifiers of docs/protocol_mechanism.md are trained again with noise that shares no recording, no class and no talker with the test, next to a twin with the old noise (same sentences, same recipe, three seeds each).
# C: pitch tracks of the test signals with two trackers (Praat, CREPE), to compare them with the pitch of the clean recording.
# Inputs: datasets vn-tone-tonefeat (training features, old noise), vn-tone-audio500 (test clips); notebook outputs vn-tone-jmix0..3 (training clips with the other noise, and DPDFNet2 output for them), vn-tone-hc500 (HarmoChrono clips), vn-tone-tonecnn (frozen tone classifiers).
import subprocess,sys,os,glob,json,time,zipfile,zlib,base64,hashlib
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); T0=time.time()
REL='https://github.com/k2-fsa/sherpa-onnx/releases/download/speech-enhancement-models/'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
SC=TMP+'/score'; FT=TMP+'/feat'; [os.makedirs(d,exist_ok=True) for d in(SC,FT)]
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
open(SC+'/meta.json','w',encoding='utf-8').write(META); open(SC+'/seg.json','wb').write(zlib.decompress(base64.b85decode(SEG)))
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
if LOCAL: GT=os.environ['VT_GTCRN']
else:
    for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4','torchcrepe'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    GT=TMP+'/gtcrn.onnx'; assert not sh(f'curl -sfL --retry 5 -o {GT} "{REL}gtcrn_simple.onnx"')
MD=os.path.dirname(find('model_C_cw0_w128.pt')[0]); chk={n:h16(GT if n=='gtcrn.onnx' else f'{MD}/{n}')==x for n,x in SHA.items()}; say('files identical to the ones used for the main results:',chk); assert all(chk.values())
uq=lambda n:[f for _,f in sorted({os.path.basename(f):f for f in find(n)}.items(),key=lambda q:(len(q[0]),q[0]))]
AUD,HCF,MIX,ENH=uq('part*.npz'),uq('hc_part*.npz'),uq('mix_*.npz'),uq('enh_*.npz'); say('audio parts',len(AUD),'| HarmoChrono parts',len(HCF),'| training pieces',len(MIX),len(ENH)); assert LIM or (len(AUD)==len(HCF)==10 and len(MIX)==len(ENH)==16)
json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,FT=FT,GT=GT,AUD=AUD,HCF=HCF,MIX=MIX,ENH=ENH,LIM=LIM,LOCAL=LOCAL,FRAMES=find('frames.npz')[0]),open(TMP+'/cfg.json','w'))
COMMON='''
import sys,os,json,glob,time,numpy as np; C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM,FT=C["LIM"],C["FT"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/lock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
def wait(F):
    while not all(os.path.exists(f) for f in F):
        if glob.glob(C["TMP"]+"/failed_*"): raise SystemExit("another worker failed")
        time.sleep(3)
def put(f,**A): np.savez(f+".tmp.npz",**A); os.rename(f+".tmp.npz",f)
def main_(f):
    try: f()
    except BaseException: open(f"{C['TMP']}/failed_{TAG}{g}","w").close(); raise
'''
TRAIN='TAG="gpu"'+COMMON+'''
NG=int(sys.argv[3])
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g%NG)
import torch,torch.nn as nn; torch.set_num_threads(1); dev="cuda" if torch.cuda.is_available() else "cpu"
from seglab import seg; from mnet import Net; import tcommon as c
def main():
    Z=np.load(C["FRAMES"]); meta=json.load(open(C["FRAMES"].replace("frames.npz","meta.json"))); P,M,idx,syl=Z["P"],Z["M"],Z["idx"],Z["syl"]; utt=meta["utt"]; H=40; PADP=np.array([0,0,0,-3,-1],"float16")
    base=json.load(open(C["SC"]+"/seg.json"))["tr"].split(" "); assert len(base)==len(syl); lab=[seg(b) for b in base]; CL={"tone":list(range(6))}; Yg={"tone":syl[:,3].astype(int)}; trs=np.array([utt[int(u)][1]=="train" for u in syl[:,0]])
    for k,nm in enumerate(("onset","vowel","coda")): CL[nm]=sorted({z[k] for z,t in zip(lab,trs) if t}); D={x:i for i,x in enumerate(CL[nm])}; Yg[nm]=np.array([D.get(z[k],-1) for z in lab])
    if g==0: json.dump(CL,open(C["OUT"]+"/classes.json","w"),ensure_ascii=False)
    have=set()
    for f in C["MIX"]: have|={k[2:] for k in np.load(f).files if k[0]=="n"}
    S={}
    for n,(u,a,b,t) in enumerate(syl): S.setdefault(int(u),[]).append((a,b,n))
    use={u for u in S if utt[u][1]=="train" and utt[u][0] in have}; noisy={int(u) for u,cd,_,_ in idx if cd==1 and int(u) in use}; assert not any(utt[u][0].startswith("F_dev_") for u in use)
    if g==0: say("training sentences",len(use),"of them also with noise",len(noisy)); json.dump(sorted(utt[u][0] for u in noisy),open(C["TMP"]+"/noisy_.json","w")); os.rename(C["TMP"]+"/noisy_.json",C["TMP"]+"/noisy.json")
    if LIM: q=sorted(noisy)[:LIM]+sorted(use-noisy)[:LIM]; use=set(q)
    def windows(it):
        XP=[];XM=[];XX=[];N=[];DU=[];me=[]
        for u,cd,p,m in it:
            n=len(p); Pp=np.concatenate([np.tile(PADP,(H,1)),p,np.tile(PADP,(H,1))]); Mp=np.pad(m,((H,H),(0,0))); tt=(np.arange(-H,n+H)+.5)/100; oth=np.zeros(n+2*H,bool); val=(tt>0)&(tt<n/100)
            for a,b,_ in S[u]: oth|=(tt>=a)&(tt<=b)
            for a,b,q in S[u]:
                ce=min(max(int(round((a+b)/2*100)),0),n-1); sl=slice(ce,ce+2*H+1); ins=(tt[sl]>=a)&(tt[sl]<=b); XP.append(Pp[sl]); XM.append(Mp[sl]); XX.append(np.c_[ins,oth[sl]&~ins,val[sl]]); N.append(q); DU.append(b-a); me.append((u,cd))
        t=lambda a,y="float16": torch.from_numpy(np.stack(a).astype(y)).to(dev)
        return dict(P=t(XP),M=t(XM),X=t(XX),n=np.array(N),dur=torch.tensor(DU,dtype=torch.float32).to(dev),c=np.array(me)[:,1])
    old=lambda sel,cs: [(int(u),int(cd),P[o:o+n],M[o:o+n]) for u,cd,o,n in idx if int(cd) in cs and int(u) in sel]
    dv=[u for u in S if utt[u][1]=="dev"]; dv=set(dv[:20] if LIM else dv); DV=windows(old(dv,(0,1,2,3))); base_=windows(old(use,(0,))); SETS={"seen":windows(old(use&noisy,(1,2,3)))}
    say("clean syllables",len(base_["n"]),"noisy, gtcrn, dpdfnet2",np.bincount(SETS["seen"]["c"],minlength=4)[1:].tolist(),"development",len(DV["n"]))
    def inp(L_,i,v):
        o=[]
        for Zs,j in zip(L_,i):
            if len(j)==0: continue
            q=[]
            if v in "AC": q.append(Zs["P"][j].float())
            if v in "BC": q.append(Zs["M"][j].float()/3)
            q.append(Zs["X"][j].float()); o.append((torch.cat(q,2),Zs["dur"][j]))
        return torch.cat([a for a,_ in o]).transpose(1,2),torch.cat([b for _,b in o])
    CFG=[(t,v,r,z,s) for s in range(3) for z in("seen","unseen") for t,v,r in(("tone","C","nat"),("tone","B","nat"),("tone","A","nat"),("tone","C","multi"),("onset","B","nat"),("vowel","B","nat"),("coda","B","nat"))]; CFG.sort(key=lambda q:q[3]=="unseen"); EP=1 if LIM else 15; BS=64 if LIM else 256; LOG=[]
    if LIM: CFG=[q for q in CFG if q[4]==0 and q[0] in("tone","onset") and q[2]=="nat" and q[1]!="A"]
    for t,v,r,z,s in CFG:
        tag=f"{t}_{v}_{r}_{z}_{s}"
        if not claim(tag): continue
        if z not in SETS:
            F=[f"{FT}/un_{k}.npz" for k in range(len(C["MIX"]))]; wait(F); U={utt[u][0]:u for u in use}; it=[]
            for f in F:
                a=np.load(f)
                for k in a.files:
                    key,cd,w=k.rsplit("|",2)
                    if w=="P" and key in U: it.append((U[key],int(cd),a[k],a[k[:-1]+"M"]))
            it.sort(key=lambda q:(q[0],q[1])); SETS[z]=windows(it); x,y=[sorted({(int(a),int(b)) for a,b in zip(SETS[q]["n"],SETS[q]["c"])}) for q in("seen","unseen")]; say("other noise: syllables",np.bincount(SETS[z]["c"],minlength=4)[1:].tolist(),"same syllables and conditions as with the old noise:",x==y); assert x==y or LIM
        Zn=SETS[z]; keep=np.flatnonzero(Zn["c"]==1) if r=="nat" else np.arange(len(Zn["n"])); n0,n1=len(base_["n"]),len(keep); n=n0+n1; Y=torch.from_numpy(np.r_[Yg[t][base_["n"]],Yg[t][Zn["n"][keep]]]).to(dev); assert int(Y.min())>=0; keep=torch.from_numpy(keep).to(dev); K=len(CL[t])
        torch.manual_seed(s); np.random.seed(s); cin=(5 if v in "AC" else 0)+(40 if v in "BC" else 0)+3; net=Net(cin,128,K).to(dev); t1=time.time(); lossf=nn.CrossEntropyLoss(label_smoothing=.05); opt=torch.optim.AdamW(net.parameters(),2e-3,weight_decay=1e-2); sched=torch.optim.lr_scheduler.OneCycleLR(opt,4e-3,total_steps=EP*(n//BS))
        for ep in range(EP):
            net.train(); p=torch.randperm(n,device=dev)
            for i in range(0,n-BS+1,BS):
                j=p[i:i+BS]; j=torch.cat([j[j<n0],j[j>=n0]]); a=j[j<n0]; x,du=inp((base_,Zn),(a,keep[j[len(a):]-n0]),v)
                if v in "AC": x[:,0]+=.1*torch.randn(len(j),1,device=dev)
                loss=lossf(net(x,du),Y[j]); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        net.eval(); q=[]
        with torch.no_grad():
            for i in range(0,len(DV["n"]),4096): q.append(net(*inp((DV,),(torch.arange(i,min(i+4096,len(DV["n"])),device=dev),),v)).argmax(1).cpu().numpy())
        ok=np.concatenate(q)==Yg[t][DV["n"]]; a={cn:round(float(100*ok[DV["c"]==k].mean()),1) for k,cn in enumerate(meta["conds"])}; a.update(tag=tag,train=n,seconds=round(time.time()-t1)); LOG.append(a); say(tag,"development set (old noise)",a)
        torch.save(dict(state={k:x.cpu() for k,x in net.state_dict().items()},var=v,width=128,cin=cin,classes=K),f"{C['TMP']}/un_{tag}.pt")
    json.dump(LOG,open(f"{C['TMP']}/devlog_{g}.json","w")); del SETS,base_,DV
    if dev=="cuda": torch.cuda.empty_cache()
    try: import torchaudio                                          # torchcrepe imports it but only needs it to read files
    except Exception: import types; sys.modules["torchaudio"]=types.ModuleType("torchaudio")
    import torchcrepe                                               # CREPE pitch of the test signals, every 20 ms, one pass without smoothing over time
    G=json.load(open(C["SC"]+"/meta.json"))["g"]; hop=320
    for f in C["AUD"]+C["HCF"]:
        b=os.path.basename(f)[:-4]
        if not claim("cr_"+b): continue
        a=np.load(f); O={}; t1=time.time(); KS=[k for k in a.files if k.split("_")[-1] in("clean","noisy","gtcrn","dpdfnet2","mix50","hc")]; KS=KS[:3] if LIM else KS
        for k in KS:
            lo,hi=(65,350) if G[int(k.split("|")[0])]=="MALE" else (100,500); x=torch.from_numpy(a[k].astype("float32")/32767)[None].to(dev)
            with torch.no_grad(): f0,pd=torchcrepe.predict(x,16000,hop,lo,hi,"tiny" if LIM else "full",decoder=torchcrepe.decode.weighted_argmax,return_periodicity=True,batch_size=1024,device=dev,pad=True)
            O[k+"|cf"]=f0[0].cpu().numpy().astype("float16"); O[k+"|cp"]=pd[0].cpu().numpy().astype("float16")
        put(f"{FT}/cr_{b}.npz",**O); say("CREPE",b,len(KS),"clips",round(time.time()-t1),"s")
main_(main)
'''
CPU='TAG="cpu"'+COMMON+'''
import tcommon as c,f0fid,sherpa_onnx as so
def main():
    G=json.load(open(C["SC"]+"/meta.json"))["g"]; m=so.OfflineSpeechDenoiserModelConfig(num_threads=1); m.gtcrn.model=C["GT"]; E=object.__new__(c.Enh); E.D={"gtcrn":so.OfflineSpeechDenoiser(so.OfflineSpeechDenoiserConfig(model=m))}
    wait([C["TMP"]+"/noisy.json"]); NK=set(json.load(open(C["TMP"]+"/noisy.json"))); U={u[0]:u[3] for u in json.load(open(C["FRAMES"].replace("frames.npz","meta.json")))["utt"]}; g_=json.load(open(C["SC"]+"/gender.json"))
    for k,(f,e) in enumerate(zip(C["MIX"],C["ENH"])):                 # features of the training clips with the other noise
        if not claim(f"un_{k}"): continue
        a,b=np.load(f),np.load(e); O={}; t1=time.time(); K=[q[2:] for q in a.files if q[0]=="n" and q[2:] in NK]; K=K[:LIM] if LIM else K
        for q in K:
            y=a["n|"+q].astype("float32")/32767
            for cd,s in((1,y),(2,E("gtcrn",y)),(3,b["e|"+q].astype("float32")/32767)): O[f"{q}|{cd}|P"],O[f"{q}|{cd}|M"]=c.frames(s,g_[q])
        put(f"{FT}/un_{k}.npz",**O); say("training features",k,len(K),"sentences",round(time.time()-t1),"s")
    for f in C["AUD"]+C["HCF"]:                                       # features and Praat pitch of the test signals
        b=os.path.basename(f)[:-4]
        if not claim("te_"+b): continue
        a=np.load(f); O={}; Q={}; t1=time.time(); KS=a.files[:LIM] if LIM else a.files
        for k in KS:
            y=a[k].astype("float32")/32767; s=G[int(k.split("|")[0])]; O[k+"|P"],O[k+"|M"]=c.frames(y,s)
            if k.split("_")[-1] in("clean","noisy","gtcrn","dpdfnet2","mix50","hc"): p=f0fid.praat(y,*((65,350) if s=="MALE" else (100,500))); Q[k+"|f"],Q[k+"|u"],Q[k+"|h"]=[z.astype("float16") for z in p]
        put(f"{FT}/tr_{b}.npz",**Q); put(f"{FT}/{b}.npz",**O); say("test features",b,len(KS),"clips",round(time.time()-t1),"s")
main_(main)
'''
open(SC+'/gender.json','w').write(json.dumps(json.loads(zlib.decompress(base64.b85decode(GENDER))))); open(TMP+'/tr.py','w').write(TRAIN); open(TMP+'/cp.py','w').write(CPU)
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); NT=1 if LOCAL else 2*NG; NC=1 if LOCAL else 4; say('gpus',NG,'| training processes',NT); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
q=[subprocess.Popen([sys.executable,TMP+'/tr.py',TMP+'/cfg.json',str(g),str(NG)],env=env) for g in range(NT)]+[subprocess.Popen([sys.executable,TMP+'/cp.py',TMP+'/cfg.json',str(g)],env=env) for g in range(NC)]
rc=[x.wait() for x in q]; say('worker exit codes',rc); assert not any(rc)
# ---------- score the 500 sentences once with every model, syllable boundaries from the clean recording
sys.path.insert(0,SC); import numpy as np,tcommon as c,tdata; from seglab import seg; from mnet import Net
dev='cuda' if torch.cuda.is_available() else 'cpu'; ME=json.load(open(SC+'/meta.json')); TE=json.load(open(SC+'/seg.json'))['te']; CL=json.load(open(OUT+'/classes.json'))
nets=[(f'tone_{v}_frozen',torch.load(f'{MD}/model_{v}_cw0_w128.pt',map_location=dev,weights_only=True)) for v in 'ABC']+[(os.path.basename(f)[3:-3],torch.load(f,map_location=dev,weights_only=True)) for f in sorted(glob.glob(TMP+'/un_*_*.pt'))]
def build(n,m): net=Net(m['cin'],m['width'],m.get('classes',6)).to(dev); net.load_state_dict(m['state']); return n,m['var'],net.eval()
nets=[build(n,m) for n,m in nets]; say('models',len(nets)); IX={k:{x:i for i,x in enumerate(CL[k])} for k in('onset','vowel','coda')}; row=[];PRED=[];CN=[]
for f in [f'{FT}/{os.path.basename(a)}' for a in AUD]:
    b=os.path.basename(f); F={}
    for z in [np.load(q) for q in(f,FT+'/hc_'+b) if os.path.exists(q)]:
        for k in z.files:
            if k.endswith('|P'): i,cd,_=k.split('|'); F.setdefault(int(i),{})[cd]=(z[k],z[k[:-1]+'M'])
    D={i:dict(syl=[(float(a),float(e),t) for a,e,t in ME['syl'][str(i)]],cond=cd) for i,cd in F.items() if ME['syl'].get(str(i))}
    if not D: continue
    Z=tdata.windows(D); n=len(Z['y']); o=[[] for _ in nets]; T=lambda a:torch.from_numpy(np.ascontiguousarray(a)).to(dev).float()
    for i in range(0,n,4096):
        s=slice(i,i+4096); P=T(Z['P'][s]); M=T(Z['M'][s])/3; X=T(Z['X'][s]); du=T(Z['dur'][s]); I={v:torch.cat(([P] if v in 'AC' else [])+([M] if v in 'BC' else [])+[X],2).transpose(1,2) for v in 'ABC'}
        with torch.no_grad(): [o[j].append(net(I[v],du).argmax(1).cpu().numpy()) for j,(_,v,net) in enumerate(nets)]
    PRED.append(np.stack([np.concatenate(x) for x in o],1).astype('int16'))
    for (i,cond,j),t in zip(Z['meta'],Z['y']):
        if cond not in CN: CN.append(cond)
        a,v,k=seg(TE[str(i)].split(' ')[j]); row.append((i,CN.index(cond),j,t,IX['onset'].get(a,-1),IX['vowel'].get(v,-1),IX['coda'].get(k,-1)))
    say('scored',b,len(row),'syllable rows')
row=np.array(row,'int16'); PRED=np.concatenate(PRED); names=[n for n,_,_ in nets]; np.savez_compressed(OUT+'/unseen_pred.npz',row=row,conds=np.array(CN),names=np.array(names),pred=PRED); say('rows',row.shape); LAB=dict(tone=3,onset=4,vowel=5,coda=6); pc=np.array([x.split('_')[2] for x in CN])[row[:,1]]; nz=np.array([x.split('_')[0] for x in CN])[row[:,1]]
for m,n in enumerate(names): ok=PRED[:,m]==row[:,LAB[n.split('_')[0]]]; print(f'{n:24s}','clean',round(100*ok[pc=='clean'].mean(),1),'| noise pooled:',{p:round(float(100*ok[(pc==p)&(nz!='none')].mean()),1) for p in('noisy','gtcrn','dpdfnet2','hc','mix50') if ((pc==p)&(nz!='none')).any()},flush=True)
TR={}
for f in sorted(glob.glob(FT+'/tr_*.npz')+glob.glob(FT+'/cr_*.npz')): z=np.load(f); TR.update({k:z[k] for k in z.files})
np.savez_compressed(OUT+'/unseen_tracks.npz',**TR); L=[]; [L.extend(json.load(open(f))) for f in glob.glob(TMP+'/devlog_*.json')]; json.dump(L,open(OUT+'/unseen_devlog.json','w'),indent=0)
with zipfile.ZipFile(OUT+'/unseen_models.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(TMP+'/un_*_*.pt')): zf.write(f,os.path.basename(f))
with zipfile.ZipFile(OUT+'/unseen_results.zip','w',zipfile.ZIP_STORED) as zf:
    for n in('unseen_pred.npz','unseen_tracks.npz','unseen_devlog.json','classes.json'): zf.write(f'{OUT}/{n}',n)
say('packed',os.path.getsize(OUT+'/unseen_results.zip')//1024,'KB results,',os.path.getsize(OUT+'/unseen_models.zip')//1024,'KB models | clips with pitch',sum(k.endswith('|f') for k in TR),sum(k.endswith('|cf') for k in TR),'| done')
