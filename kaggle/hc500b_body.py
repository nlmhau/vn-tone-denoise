# Kaggle CPU script, run after hc500 (built by kbuild.py: FILES + META + SHA + this file). Zipformer transcripts and the frozen tone classifiers on the HarmoChrono clips.
# Inputs, both as notebook outputs: vn-tone-hc500 (enhanced audio, alignments, transcripts) and vn-tone-tonecnn (the frozen classifiers). No dataset is needed.
# Output: hc500_results.zip with every small result file (no audio).
import subprocess,sys,os,glob,json,time,zipfile,pickle,re,hashlib,unicodedata as u
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; NP=4; T0=time.time()
ZURL='https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-zipformer-vi-int8-2025-04-20.tar.bz2'
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:110],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-300:],flush=True); return r.returncode
SC=TMP+'/score'; os.makedirs(SC,exist_ok=True)
for n,t in FILES.items(): open(f'{SC}/{n}','w',encoding='utf-8').write(t)
open(SC+'/meta.json','w',encoding='utf-8').write(META)
if LOCAL: ZF=os.environ['VT_ZF']
else:
    for pk in('praat-parselmouth==0.4.7','sherpa-onnx==2.0.4'):
        if sh(f'{sys.executable} -m pip install -q {pk}'): sh(f'{sys.executable} -m pip install -q {pk.split("==")[0]}')
    import urllib.request,tarfile; urllib.request.urlretrieve(ZURL,TMP+'/z.tar.bz2'); tarfile.open(TMP+'/z.tar.bz2').extractall(TMP+'/zf'); ZF=os.path.dirname(glob.glob(TMP+'/zf/**/tokens.txt',recursive=True)[0])
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); HCD=os.path.dirname(find('hc_part0.npz')[0]); MD=os.path.dirname(find('model_C_cw0_w128.pt')[0])
h16=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:16]; chk={n:h16(d+'/'+n)==x for d in(MD,ZF) for n,x in SHA.items() if os.path.exists(d+'/'+n)}; print('files identical to the ones used for the main results:',chk,flush=True)
assert len(chk)==len(SHA) and all(chk[n] for n in chk if n.startswith('model_')),'frozen classifier files differ'
print('hc files',len(os.listdir(HCD)),'| models',MD,'| zipformer',ZF,flush=True)
open(TMP+'/w2.py','w').write('''
import sys,glob,json,pickle,time,numpy as np; SC,HCD,TMP,ZF,g,NP=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],int(sys.argv[5]),int(sys.argv[6]); sys.path.insert(0,SC)
import sherpa_onnx as s,tcommon as c
R=s.OfflineRecognizer.from_transducer(encoder=ZF+'/encoder-epoch-12-avg-8.int8.onnx',decoder=ZF+'/decoder-epoch-12-avg-8.onnx',joiner=ZF+'/joiner-epoch-12-avg-8.int8.onnx',tokens=ZF+'/tokens.txt',num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
G=json.load(open(SC+'/meta.json'))['g']; H={};F={}; t=time.time(); n=0
for f in sorted(glob.glob(HCD+'/hc_part*.npz'))[g::NP]:
    z=np.load(f)
    for k in z.files:
        i=int(k.split('|')[0]); y=z[k].astype('float32')/32767; H[k]=asr(y); F.setdefault(i,{})[k.split('|')[1]]=c.frames(y,G[i]); n+=1
    print('[worker',g,']',f[-9:],n,'clips',round(time.time()-t),'s',flush=True)
if g==0 and glob.glob(HCD+'/variant_check.npz'):
    z=np.load(HCD+'/variant_check.npz'); json.dump({k:asr(z[k].astype('float32')/32767) for k in z.files},open(TMP+'/variant_zip.json','w'),ensure_ascii=False)
json.dump(H,open(f'{TMP}/zip_{g}.json','w'),ensure_ascii=False); pickle.dump(F,open(f'{TMP}/fr_{g}.pkl','wb'))
''')
q=[subprocess.Popen([sys.executable,TMP+'/w2.py',SC,HCD,TMP,ZF,str(g),str(NP)]) for g in range(NP)]; rc=[x.wait() for x in q]; print('worker exit codes',rc,round(time.time()-T0),'s',flush=True); assert not any(rc)
sys.path.insert(0,SC); import numpy as np,pandas as pd,torch,tcommon as c,tdata; from tnet import predict
M=json.load(open(SC+'/meta.json')); cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip(); H={};F={};AL={}
for g in range(NP):
    H.update(json.load(open(f'{TMP}/zip_{g}.json')))
    for i,cd in pickle.load(open(f'{TMP}/fr_{g}.pkl','rb')).items(): F.setdefault(i,{}).update(cd)
for f in find('al_hc_*.json'): AL.update(json.load(open(f)))
with open(OUT+'/hc_zip.jsonl','w',encoding='utf-8') as o:
    for k,h in H.items(): o.write(json.dumps({'k':k,'hyp':h},ensure_ascii=False)+'\n')
D={};D2={};fail=[]
for i,cd in F.items():
    S0=[(float(a),float(b),t) for a,b,t in M['syl'].get(str(i),[])]; ws=cl(M['txt'][i]).split()
    if not S0: continue
    D[i]=dict(syl=S0,cond=cd)
    for cond,fr in cd.items():
        a=AL.get(f'{i}|{cond}'); S=c.syllables(dict(words=ws,al=a['al'])) if a else None
        if S is None or len(S)!=len(S0) or any(x[2]!=y[2] for x,y in zip(S,S0)): fail.append(f'{i}|{cond}'); S=S0
        D2[(i,cond)]=dict(syl=S,cond={cond:fr})
def table(Z,key,suf):
    m=pd.DataFrame([(key(k),cd,j) for k,cd,j in Z['meta']],columns=['i','cond','j']); m['ref']=Z['y']
    for v in 'ABC': m[v+suf]=predict(f'{MD}/model_{v}_cw0_w128.pt',Z)
    return m
Z=tdata.windows(D); mc=table(Z,lambda k:k,'_clean'); del Z; Z=tdata.windows(D2); mo=table(Z,lambda k:k[0],'_own'); del Z; m=mc.merge(mo,on=['i','cond','j','ref'],validate='one_to_one'); assert len(m)==len(mc)==len(mo)
bad=(m.i.astype(str)+'|'+m.cond).isin(fail).values
for v in 'ABC': m.loc[bad,v+'_own']=-1
m.to_csv(OUT+'/hc_tone_syllables.csv.gz',index=False); json.dump(dict(failed_own_alignment=fail,clips=len(H),syllables=len(m),files_identical=chk),open(OUT+'/hc500b_info.json','w'))
print('clips',len(H),'sentences',len(D),'syllable rows',len(m),'own alignment unusable',len(fail)); k=m.cond.str.split('_',expand=True)[2]
print('tone accuracy % (all four noise conditions together):',{f'{p} {v}{s}':float(round(100*(m.loc[k==p,v+s]==m.loc[k==p,'ref']).mean(),1)) for p in sorted(set(k)) for v in 'CAB' for s in('_clean','_own')})
with zipfile.ZipFile(OUT+'/hc500_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in [OUT+'/hc_zip.jsonl',OUT+'/hc_tone_syllables.csv.gz',OUT+'/hc500b_info.json']+find('asr_*.jsonl')+find('al_hc_*.json')+glob.glob(TMP+'/variant_zip.json'): zf.write(f,os.path.basename(f))
print('packed',os.path.getsize(OUT+'/hc500_results.zip')//1024,'KB | total',round(time.time()-T0),'s')
