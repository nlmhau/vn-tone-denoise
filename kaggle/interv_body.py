# Kaggle GPU script for parts A and B of docs/protocol_intervention.md (built by kbuild_interv.py: FILES + META + REG + SHA + this file).
# VT_SET=region: signals in which only the onsets, only the rhymes or only the rest of a sentence are enhanced (part A). VT_SET=source: voice source and spectral envelope taken from different versions of a sentence, and pitch replaced alone (part B).
# VT_SET=hc (addition of 05:00 UTC, exploratory): the key contrasts of both parts with HarmoChrono as the enhanced signal, Zipformer and PhoWhisper-small only; needs its clips (hc_part*.npz, notebook vn-tone-hc500, folder VT_HC).
# VT_SET=robust (part T, after a second review): T1 the exchanged onset stretch moved by up to 20 ms, and the first and last part of the rhyme; T2 the clean pitch contour split into a slow and a fast part. Zipformer and PhoWhisper-small only.
# VT_SET=cross (part S, planned after the results of parts A and B): the voice source of the clean recording with the spectral envelope of the noisy and of the enhanced signals; the gain of the enhancer split into a broad and a fine part. Needs the HarmoChrono clips as well. VT_PART=k/n: only every n-th block of ten sentences, starting with block k.
# Inputs: dataset vn-tone-audio500 (test clips), vn-tone-phowhisper-small, frozen tone classifiers (model_?_cw0_w128.pt). Four CPU workers make the signals, run Zipformer and the tone features; the GPU workers run PhoWhisper-small and Whisper-large-v3.
import subprocess,sys,os,glob,json,time,zipfile,hashlib,zlib,base64
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; LIM=int(os.environ.get('VT_LIMIT','0')); SET=os.environ['VT_SET']; PA,PB=map(int,os.environ.get('VT_PART','0/1').split('/')); T0=time.time()
ZURL='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2'
def say(*a): print(f'[{time.time()-T0:6.0f}s]',*a,flush=True)
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); say('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:]); return r.returncode
SC=TMP+'/score'; FT=TMP+'/iv'; [os.makedirs(d,exist_ok=True) for d in(SC,FT)]; sh("lscpu | grep -E 'Model name' | head -1")
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
open(SC+'/meta.json','w',encoding='utf-8').write(META); open(SC+'/reg.json','wb').write(zlib.decompress(base64.b85decode(REG)))
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]
if LOCAL: ZF=os.environ['VT_ZF']
else:
    for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4','pyworld==0.3.5'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    import urllib.request,tarfile; urllib.request.urlretrieve(ZURL,TMP+'/z.tar.bz2'); tarfile.open(TMP+'/z.tar.bz2').extractall(TMP+'/zf'); ZF=os.path.dirname(glob.glob(TMP+'/zf/**/tokens.txt',recursive=True)[0]); SET in('hc','robust') or sh(sys.executable+' -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])"')
MD=os.path.dirname(find('model_C_cw0_w128.pt')[0]); chk={n:h16((MD if n.startswith('model_') else ZF)+'/'+n)==x for n,x in SHA.items()}; say('files identical to the ones used for the main results:',chk); assert all(chk.values())
AUD=[f for _,f in sorted({os.path.basename(f):f for f in find('part*.npz')}.items())]; say('audio parts',len(AUD)); assert LIM or len(AUD)==10
PHO=[os.path.dirname(f) for f in find('preprocessor_config.json') if os.path.exists(os.path.dirname(f)+'/model.safetensors')][0]
WI={}                                                                # sentence -> audio part
for f in AUD:
    for q in zipfile.ZipFile(f).namelist(): WI.setdefault(int(q.split('|')[0]),f)
HC={} if SET not in('hc','cross') else {int(q.split('|')[0]):f for f in sorted(glob.glob(os.environ.get('VT_HC',IN)+'/**/hc_part*.npz',recursive=True)) for q in zipfile.ZipFile(f).namelist()}; assert not HC or LIM or set(HC)==set(WI)
I=sorted(set(WI)&set(HC)) if SET in('hc','cross') else sorted(WI); I=I[:LIM] if LIM else [i for n,i in enumerate(I) if n//10%PB==PA]; BL=[I[a:a+(1 if LIM else 10)] for a in range(0,len(I),1 if LIM else 10)]; say('set',SET,'| part',PA,'of',PB,'| sentences',len(I),'| blocks',len(BL)); assert LIM or len(I)*PB==500
json.dump(dict(OUT=OUT,TMP=TMP,SC=SC,FT=FT,ZF=ZF,MD=MD,SET=SET,ASR=[('pho',PHO)]+([] if SET in('hc','robust') else [('large',PHO if LOCAL else 'openai/whisper-large-v3')]),WI=WI,HC=HC,BL=BL,LIM=LIM,LOCAL=LOCAL),open(TMP+'/cfg.json','w'))
COMMON='''
import sys,os,json,glob,time,warnings,numpy as np; warnings.filterwarnings("ignore"); C=json.load(open(sys.argv[1])); g=int(sys.argv[2]); T0=time.time(); sys.path.insert(0,C["SC"]); LIM,FT,BL=C["LIM"],C["FT"],C["BL"]
def say(*a): print(f"[{time.strftime('%T')} {TAG}{g}]",*a,flush=True)
def claim(n):
    try: os.close(os.open(f"{C['TMP']}/ivlock_{n}",os.O_CREAT|os.O_EXCL)); return True
    except FileExistsError: return False
def failed(): return bool(glob.glob(C["TMP"]+"/failed_*"))
def put(f,**A): np.savez(f+".tmp.npz",**A); os.rename(f+".tmp.npz",f)
def text(f,o): open(f+".tmp","w",encoding="utf-8").write(chr(10).join(o)+chr(10)); os.rename(f+".tmp",f)
def main_(f):
    try: f()
    except BaseException: open(f"{C['TMP']}/failed_{TAG}{g}","w").close(); raise
'''
GPU='TAG="gpu"'+COMMON+'''
if not C["LOCAL"]: os.environ["CUDA_VISIBLE_DEVICES"]=str(g)
import torch,transformers; transformers.logging.set_verbosity_error(); from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP; dev="cuda" if torch.cuda.is_available() else "cpu"; dt=torch.float16 if dev=="cuda" else torch.float32
def main():
    for name,path in C["ASR"]:
        p=WP.from_pretrained(path); m=WM.from_pretrained(path,torch_dtype=dt).to(dev).eval(); nc=0; t1=time.time()
        for b in range(len(BL)):
            f=f"{FT}/sig_{b}.npz"
            while not os.path.exists(f):
                if failed(): raise SystemExit("another worker failed")
                time.sleep(2)
            if not claim(f"{name}_{b}"): continue
            z=np.load(f); K=[k for k in z.files if name=="pho" or not (k.split("_")[-1].startswith(("rG","wG","pG","gG","gH","xG","xH")) or k.split("_")[-1] in("wCG",)+(("G","H") if C["SET"]=="cross" else ()))]; K=K[:3] if C["LOCAL"] else K; D={k:z[k] for k in K}; K.sort(key=lambda q:len(D[q])); o=[]          # Whisper-large-v3 leaves out the hybrids made from GTCRN
            for a in range(0,len(K),24):
                q=K[a:a+24]; x=p.feature_extractor([D[k].astype("float32")/32768 for k in q],sampling_rate=16000,return_tensors="pt").input_features.to(dev,dt)
                with torch.no_grad(): r=m.generate(x,language="vi",task="transcribe",num_beams=1,do_sample=False,max_new_tokens=12 if C["LOCAL"] else 225)
                o+=[json.dumps({"k":k,"hyp":h},ensure_ascii=False) for k,h in zip(q,p.batch_decode(r,skip_special_tokens=True))]
            text(f"{FT}/{name}_{b}.jsonl",o); nc+=len(K); say(name,"block",b,nc,"clips",round(time.time()-t1),"s")
        del m
        if dev=="cuda": torch.cuda.empty_cache()
main_(main)
'''
CPU='TAG="cpu"'+COMMON+'''
import sherpa_onnx as s,tcommon as c,ivlib as L; ZF=C["ZF"]; ME=json.load(open(C["SC"]+"/meta.json")); G=ME["g"]; RG=json.load(open(C["SC"]+"/reg.json")); CO=[f"{a}_{b}" for a in("env","babble") for b in(0,5)]
R=s.OfflineRecognizer.from_transducer(encoder=ZF+"/encoder-epoch-12-avg-8.int8.onnx",decoder=ZF+"/decoder-epoch-12-avg-8.onnx",joiner=ZF+"/joiner-epoch-12-avg-8.int8.onnx",tokens=ZF+"/tokens.txt",num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
i16=lambda x:(np.clip(x,-1,1)*32767).astype("int16")
def region(x,V,S):
    m=L.region_masks(S,len(x)); O={}; y,e,h=V["noisy"],V["dpdfnet2"],V["gtcrn"]; O["N"]=y; O["E"]=e; O["G"]=h; mk=dict(O=m["O"],R=m["R"],P=m["P"],OR=m["O"]+m["R"],OP=m["O"]+m["P"],RP=m["R"]+m["P"])
    for a,b in mk.items(): O["rE"+a]=L.swap(y,e,b); O["rG"+a]=L.swap(y,h,b)          # rE<parts>: these parts from the enhanced signal, the others noisy
    O["rEM"]=L.swap(y,e,m["M"]); O["rNM"]=L.swap(e,y,m["M"])                          # a part of the rhyme that is as long as the onset: enhanced in the noisy signal, noisy in the enhanced signal
    for a in "ORM": O["cE"+a]=L.swap(e,V["x"],m[a])                                   # clean recording put back into the enhanced signal
    return O
def source(x,V,lo,hi,K,cc,S):
    y,e,h=V["noisy"],V["dpdfnet2"],V["gtcrn"]; n=len(x); O=dict(N=y,E=e,G=h); fc,apc=cc["f"],cc["ap"]; W=L.world_syn
    for a,z in(("E",e),("G",h)):                                                      # w<source><envelope>, vocoder; the source is pitch, voicing and aperiodicity
        f,sp,ap=L.world_parts(z,lo,hi); O[f"w{a}{a}"]=W(f,sp,ap,n); O[f"wC{a}"]=W(fc,L.world_env(z,fc),apc,n); O[f"w{a}C"]=W(f,L.world_env(x,f),ap,n)
    O["wFE"]=W(cc["flat"],L.world_env(e,fc),apc,n)
    for a,z in(("E",e),("N",y),("G",h)): O[f"p{a}{a}"]=L.psola(z,lo,hi); O[f"p{a}C"]=L.psola(z,lo,hi,K["clean"]); O[f"p{a}F"]=L.psola(z,lo,hi,K["flat"])          # pitch alone, overlap-add: own, clean, flat
    m=L.region_masks(S,n)["O"]
    for a in("pEE","pEC"): O[a+"o"]=L.swap(O[a],V["x"],m)                             # the same with clean onsets: pitch and onset restored together
    return O
def harmo(x,V,lo,hi,K,cc,S):                                                         # key contrasts of parts A and B, enhanced signal: HarmoChrono
    y,e=V["noisy"],V["hc"]; n=len(x); W=L.world_syn; m=L.region_masks(S,n); f,sp,ap=L.world_parts(e,lo,hi)
    O=dict(N=y,E=e,rEO=L.swap(y,e,m["O"]),rEM=L.swap(y,e,m["M"]),wEE=W(f,sp,ap,n),wCE=W(cc["f"],L.world_env(e,cc["f"]),cc["ap"],n),wEC=W(f,L.world_env(x,f),ap,n))
    for a,z in(("E",e),("N",y)): O[f"p{a}{a}"]=L.psola(z,lo,hi); O[f"p{a}C"]=L.psola(z,lo,hi,K["clean"])
    return O
def robust(x,V,lo,hi,K,S):                                                          # part T. T1: one stretch per syllable from the enhanced clip, moved or placed elsewhere in the rhyme; T2: the clean pitch contour, its slow part or its fast part on the enhanced clip
    y,e=V["noisy"],V["dpdfnet2"]; n=len(x); m=L.region_masks(S,n); m.update(L.stretch_masks(S,n)); O=dict(N=y,E=e)
    for a,b in(("rEO","O"),("rEM","M"),("rEOa","Oa"),("rEOb","Ob"),("rEOc","Oc"),("rEOd","Od"),("rES","S"),("rEL","L")): O[a]=L.swap(y,e,m[b])
    for a,b in(("pEC","clean"),("pEF","flat"),("pES","slow"),("pED","fast")): O[a]=L.psola(e,lo,hi,K[b])
    return O
def cross(x,V,f,ap):                                                                  # part S. f, ap: pitch, voicing and aperiodicity of the clean recording (the whole voice source)
    n=len(x); Z=dict(N=V["noisy"],E=V["dpdfnet2"],G=V["gtcrn"],H=V["hc"]); O=dict(Z); S=L.stft(Z["N"])
    for e in "EGH":                                                                   # g<enhancer><part of its gain>: B broad, F fine, A both; phase of the noisy signal
        b,h=L.gain_split(S,L.stft(Z[e])); O[f"g{e}B"]=L.gain_apply(S,n,b); O[f"g{e}F"]=L.gain_apply(S,n,h)
        if e=="E": O["gEA"]=L.gain_apply(S,n,b+h)
    for a in [q for q in O if q!="gEA"]: O["x"+a.lstrip("g")]=L.world_syn(f,L.world_env(O[a],f),ap,n)        # x<signal>: source of the clean recording, spectral envelope of that signal (EB: noisy signal after the broad part of the gain, and so on)
    for a in "NE": O["v"+a]=L.world_syn(f,L.world_env(Z[a],f),L.world_ap(Z[a],f),n)    # v<signal>: only pitch and voicing of the clean recording, aperiodicity and envelope of that signal
    return {a:z/max(1.,float(np.abs(z).max())) for a,z in O.items()}                  # no clipping
def level(x,A):                                                                       # y0=a0(x+n), y5=a5(x+kn): the scale of the speech in both mixtures, exact because n is the same noise
    k=10**(-5/20); (p,q),*_=np.linalg.lstsq(np.c_[A[5],A[0]].astype("float64"),x.astype("float64"),rcond=None); return {5:1/(p*(1-k)),0:-k/(q*(1-k))}
FEATX=("C","N","E","G","H","gEB","gEF","gEA","gGB","gGF","gHB","gHF")
FEAT=("pEE","pEC","pEF","pNN","pNC","pNF","pCC","pCF","wCC","wFC","wEE","wCE","wEC","wFE","pES","pED","pCS","pCD")
def make(b):
    D={}; z=None; pf=None; hz=None; ph=None
    for i in BL[b]:
        f=C["WI"][str(i)]
        if f!=pf: z=np.load(f); pf=f
        if C["HC"] and C["HC"][str(i)]!=ph: ph=C["HC"][str(i)]; hz=np.load(ph)
        F=lambda q:(hz if q.endswith("_hc") else z)[q].astype("float32")/32767; x=F(f"{i}|none_99_clean"); D[f"{i}|none_99_C"]=x; lo,hi=(65,350) if G[i]=="MALE" else (100,500); S=[(w,)+((None,)*3 if a is None else (a/1000,r/1000,e/1000)) for w,a,r,e in RG[str(i)]]
        if C["SET"] in("source","hc"):
            t,q=L.praat_pitch(x,lo,hi); v=q>0; md=float(np.median(q[v])) if v.any() else 150.; K=dict(clean=(t[v],q[v]),flat=(t[v],np.full(int(v.sum()),md))); f0,sp,ap=L.world_parts(x,lo,hi); mw=float(np.median(f0[f0>0])) if (f0>0).any() else 150.; cc=dict(f=f0,ap=ap,flat=np.where(f0>0,mw,0.)); n=len(x)
            for a,q in(("wCC",L.world_syn(f0,sp,ap,n)),("wFC",L.world_syn(cc["flat"],sp,ap,n)),("pCC",L.psola(x,lo,hi)),("pCF",L.psola(x,lo,hi,K["flat"]))): D[f"{i}|none_99_{a}"]=q
            if C["SET"]=="hc": [D.pop(f"{i}|none_99_{a}") for a in("wFC","pCF")]
        if C["SET"]=="robust":
            t,q=L.praat_pitch(x,lo,hi); v=q>0; md=float(np.median(q[v])) if v.any() else 150.; sl,fa=L.slow_fast(t[v],q[v]); K=dict(clean=(t[v],q[v]),flat=(t[v],np.full(int(v.sum()),md)),slow=(t[v],sl),fast=(t[v],fa))
            for a,q in(("pCC",L.psola(x,lo,hi)),("pCF",L.psola(x,lo,hi,K["flat"])),("pCS",L.psola(x,lo,hi,K["slow"])),("pCD",L.psola(x,lo,hi,K["fast"]))): D[f"{i}|none_99_{a}"]=q
        if C["SET"]=="cross": f0,sp,_=L.world_parts(x,lo,hi); apc=L.world_ap(x,f0); D[f"{i}|none_99_xC"]=L.world_syn(f0,sp,apc,len(x))
        LV={a:level(x,{b:F(f"{i}|{a}_{b}_noisy") for b in(0,5)}) for a in("env","babble")}; assert all(.05<q<1.01 for d in LV.values() for q in d.values()),(i,LV)
        for cd in CO:
            V={p:F(f"{i}|{cd}_{p}") for p in(("noisy","hc") if C["SET"]=="hc" else ("noisy","dpdfnet2","gtcrn")+(("hc",) if C["SET"]=="cross" else ()))}; assert len({len(q) for q in V.values()}|{len(x)})==1; V["x"]=(x*LV[cd.split("_")[0]][int(cd.split("_")[1])]).astype("float32"); O=cross(x,V,f0,apc) if C["SET"]=="cross" else region(x,V,S) if C["SET"]=="region" else robust(x,V,lo,hi,K,S) if C["SET"]=="robust" else (harmo if C["SET"]=="hc" else source)(x,V,lo,hi,K,cc,S)
            for a,q in O.items(): D[f"{i}|{cd}_{a}"]=q
    put(f"{FT}/sig_{b}.npz",**{k:i16(q) for k,q in D.items()}); return len(D)
def main():
    while True:
        if failed(): raise SystemExit("another worker failed")
        t1=time.time(); made=[b for b in range(len(BL)) if os.path.exists(f"{FT}/sig_{b}.npz")]; used=sum(os.path.exists(f"{FT}/pho_{b}.jsonl") for b in made); todo=[b for b in range(len(BL)) if not os.path.exists(f"{C['TMP']}/ivlock_make_{b}")]
        if todo and len(made)-used<8:
            for b in todo:
                if claim(f"make_{b}"): n=make(b); say("signals of block",b,n,"clips",round(time.time()-t1),"s"); break
            continue
        for b in made:                                                 # Zipformer and, for the pitch signals, the features of the tone classifiers
            if claim(f"zip_{b}"):
                z=np.load(f"{FT}/sig_{b}.npz"); o=[];A={}
                for k in z.files:
                    x=z[k].astype("float32")/32767; o.append(json.dumps({"k":k,"hyp":asr(x)},ensure_ascii=False))
                    if (C["SET"]!="hc" and k.split("|")[1].split("_",2)[2] in (FEATX if C["SET"]=="cross" else FEAT)) or (C["SET"] in("source","robust") and k.split("_")[-1] in("C","N","E")): A[k+"|P"],A[k+"|M"]=c.frames(x,G[int(k.split("|")[0])])
                if A: put(f"{FT}/feat_{b}.npz",**A)
                text(f"{FT}/zip_{b}.jsonl",o); say("Zipformer block",b,len(o),"clips",round(time.time()-t1),"s"); break
        else:
            if not todo and all(os.path.exists(f"{C['TMP']}/ivlock_zip_{b}") for b in range(len(BL))): return
            time.sleep(3)
main_(main)
'''
for n,t in(('gpu',GPU),('cpu',CPU)): open(f'{TMP}/{n}.py','w').write(t)
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); say('gpu workers',NG); env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1') if not LOCAL else dict(os.environ)
q=[subprocess.Popen([sys.executable,f'{TMP}/{n}.py',TMP+'/cfg.json',str(g)],env=env) for n,k in(('gpu',NG),('cpu',2 if LOCAL else 4)) for g in range(k)]; rc=[x.wait() for x in q]; say('exit codes',rc); assert not any(rc)
FF=sorted(glob.glob(FT+'/feat_*.npz'))
if FF:                                                               # tone accuracy of the frozen classifiers on the pitch signals: did the change of pitch do what it should?
    sys.path.insert(0,SC); import numpy as np,tdata; from mnet import Net
    dev='cuda' if torch.cuda.is_available() else 'cpu'; ME=json.load(open(SC+'/meta.json')); nets=[]; row=[];PR=[];CN=[]
    for v in 'ABC': m=torch.load(f'{MD}/model_{v}_cw0_w128.pt',map_location=dev,weights_only=True); net=Net(m['cin'],m['width'],6).to(dev); net.load_state_dict(m['state']); nets.append((v,net.eval()))
    for f in FF:
        z=np.load(f); F={}
        for k in z.files:
            if k.endswith('|P'): i,cd,_=k.split('|'); F.setdefault(int(i),{})[cd]=(z[k],z[k[:-1]+'M'])
        D={i:dict(syl=[(float(a),float(e),t) for a,e,t in ME['syl'][str(i)]],cond=cd) for i,cd in F.items() if ME['syl'].get(str(i))}
        if not D: continue
        Z=tdata.windows(D); T=lambda a:torch.from_numpy(np.ascontiguousarray(a)).to(dev).float(); o=[[] for _ in nets]
        for a in range(0,len(Z['y']),4096):
            j=slice(a,a+4096); P=T(Z['P'][j]); M=T(Z['M'][j])/3; X=T(Z['X'][j]); du=T(Z['dur'][j])
            with torch.no_grad(): [o[n].append(net(torch.cat(([P] if v in 'AC' else [])+([M] if v in 'BC' else [])+[X],2).transpose(1,2),du).argmax(1).cpu().numpy()) for n,(v,net) in enumerate(nets)]
        PR.append(np.stack([np.concatenate(x) for x in o],1).astype('int8'))
        for (i,cd,j),t in zip(Z['meta'],Z['y']):
            if cd not in CN: CN.append(cd)
            row.append((i,CN.index(cd),j,t))
    row=np.array(row,'int16'); PR=np.concatenate(PR); np.savez_compressed(f'{FT}/tone_{SET}.npz',row=row,conds=np.array(CN),pred=PR,names=np.array(['A','B','C'])); ar=np.array([x.split('_',2)[2] for x in CN])[row[:,1]]
    for a in dict.fromkeys(ar): print(f'{a:4s} tone accuracy A B C',*(round(float(100*(PR[ar==a,n]==row[ar==a,3]).mean()),1) for n in range(3)),flush=True)
with zipfile.ZipFile(f'{OUT}/interv_{SET}.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(glob.glob(FT+'/*.jsonl')+glob.glob(FT+'/tone_*.npz')): zf.write(f,os.path.basename(f))
say('packed',os.path.getsize(f'{OUT}/interv_{SET}.zip')//1024,'KB | files',len(glob.glob(FT+'/*.jsonl')),'| done')
