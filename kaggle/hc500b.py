# Kaggle CPU script, run after hc500: zipformer transcripts and the frozen tone classifiers on the HarmoChrono clips.
# Inputs: the output of vn-tone-hc500 (kernel source) and the private dataset vn-tone-score (frozen models, zipformer, tcommon.py, tdata.py, tnet.py, meta.json).
# Output: hc500_results.zip with every small result file (no audio).
import subprocess,sys,os,glob,json,time,zipfile,pickle,re,unicodedata as u
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); TMP=os.environ.get('VT_TMP','/tmp'); LOCAL=os.environ.get('VT_LOCAL')=='1'; NP=4; T0=time.time()
if not LOCAL:
    r=subprocess.run(f'{sys.executable} -m pip install -q praat-parselmouth==0.4.7 sherpa-onnx==2.0.4',shell=True,capture_output=True,text=True); print('pip exit',r.returncode,(r.stdout+r.stderr).strip()[-400:],flush=True)
find=lambda n:sorted(glob.glob(IN+'/**/'+n,recursive=True)); SC=os.path.dirname(find('tnet.py')[0]); HCD=os.path.dirname(find('hc_part0.npz')[0]); print('score files',sorted(os.listdir(SC)),'| hc files',len(os.listdir(HCD)),flush=True)
open(TMP+'/w2.py','w').write('''
import sys,glob,json,pickle,time,numpy as np; SC,HCD,TMP,g,NP=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); sys.path.insert(0,SC)
import sherpa_onnx as s,tcommon as c
R=s.OfflineRecognizer.from_transducer(encoder=SC+'/encoder-epoch-12-avg-8.int8.onnx',decoder=SC+'/decoder-epoch-12-avg-8.onnx',joiner=SC+'/joiner-epoch-12-avg-8.int8.onnx',tokens=SC+'/tokens.txt',num_threads=1)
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
q=[subprocess.Popen([sys.executable,TMP+'/w2.py',SC,HCD,TMP,str(g),str(NP)]) for g in range(NP)]; rc=[x.wait() for x in q]; print('worker exit codes',rc,round(time.time()-T0),'s',flush=True); assert not any(rc)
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
    for v in 'ABC': m[v+suf]=predict(f'{SC}/model_{v}_cw0_w128.pt',Z)
    return m
Z=tdata.windows(D); mc=table(Z,lambda k:k,'_clean'); del Z; Z=tdata.windows(D2); mo=table(Z,lambda k:k[0],'_own'); del Z; m=mc.merge(mo,on=['i','cond','j','ref'],validate='one_to_one'); assert len(m)==len(mc)==len(mo)
bad=(m.i.astype(str)+'|'+m.cond).isin(fail).values
for v in 'ABC': m.loc[bad,v+'_own']=-1
m.to_csv(OUT+'/hc_tone_syllables.csv.gz',index=False); json.dump(dict(failed_own_alignment=fail,clips=len(H),syllables=len(m)),open(OUT+'/hc500b_info.json','w'))
print('clips',len(H),'sentences',len(D),'syllable rows',len(m),'own alignment unusable',len(fail)); k=m.cond.str.split('_',expand=True)[2]
print('tone accuracy % (all four noise conditions together):',{f'{p} {v}{s}':float(round(100*(m.loc[k==p,v+s]==m.loc[k==p,'ref']).mean(),1)) for p in sorted(set(k)) for v in 'CAB' for s in('_clean','_own')})
with zipfile.ZipFile(OUT+'/hc500_results.zip','w',zipfile.ZIP_DEFLATED) as zf:
    for f in [OUT+'/hc_zip.jsonl',OUT+'/hc_tone_syllables.csv.gz',OUT+'/hc500b_info.json']+find('asr_*.jsonl')+find('al_hc_*.json')+glob.glob(TMP+'/variant_zip.json'): zf.write(f,os.path.basename(f))
print('packed',os.path.getsize(OUT+'/hc500_results.zip')//1024,'KB | total',round(time.time()-T0),'s')
