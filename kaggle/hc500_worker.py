# worker for one GPU (built by kbuild.py: kalign.py + this file, written to /tmp by hc500_main.py). usage: w.py gpu_index n_gpus
# 1) HarmoChrono on the noisy clips  2) PhoWhisper-small and Whisper-large-v3 on noisy / hc / mix50hc  3) alignment of the new clips
import os,sys; g,NG=int(sys.argv[1]),int(sys.argv[2])
if os.environ.get('VT_LOCAL')!='1': os.environ['CUDA_VISIBLE_DEVICES']=str(g)
import glob,time
IN=os.environ.get('VT_IN','/kaggle/input'); OUT=os.environ.get('VT_OUT','/kaggle/working'); LIM=int(os.environ.get('VT_LIMIT','0')); dev='cuda' if torch.cuda.is_available() else 'cpu'
HC_REV='e9262370079b3ab80a59e26f38d2263635498d32'; LARGE='openai/whisper-large-v3'; LARGE_REV='06f233fe06e710322aca913c1bc4249a0d71fce1'
say=lambda *a:print(f'[worker {g}]',*a,flush=True); T0=time.time()
F=sorted({f.split('/')[-1]:f for f in glob.glob(IN+'/**/part*.npz',recursive=True)}.values()); assert len(F)==10 or LIM,F
F=F[g::NG][:1] if LIM else F[g::NG]; TXT=json.load(open(os.environ.get('VT_TXT','/tmp/texts.json'))); part=lambda f:f.split('/')[-1][4:-4]; i16=lambda a:(np.clip(a,-1,1)*32767).astype('int16')
# ---------- 1. HarmoChrono
import onnxruntime as ort
try: ort.preload_dlls()
except Exception: pass
from harmochrono import VoiceIsolator
make=lambda variant,device: VoiceIsolator.from_pretrained('base_16k',variant=variant,device=device,threads=2,revision=HC_REV)
def run(m,y):
    o=np.asarray(m.process_array(y,16000),dtype='float32'); L=min(len(o),len(y)); return np.pad(o[:L],(0,len(y)-L))
hc=None
if dev=='cuda':
    try: hc=make('block64_fp16','cuda'); assert hc.active_provider!='CPUExecutionProvider',hc.active_provider; run(hc,np.random.default_rng(0).normal(0,.05,16000).astype('float32')); mode='block64_fp16'
    except Exception as e: say('GPU HarmoChrono unavailable:',repr(e)[:400]); hc=None
if hc is None: hc=make('int8','cpu'); mode='int8'
say('HarmoChrono variant',mode,'provider',hc.active_provider); ta=th=0
for f in F:
    z=np.load(f); K=[k for k in z.files if k.endswith('_noisy')]; K=K[:LIM] if LIM else K; A={}
    for k in K:
        y=z[k].astype('float32')/32767; t=time.time(); h=run(hc,y); th+=time.time()-t; ta+=len(y)/16000; b=k[:-5]; A[b+'hc']=i16(h); A[b+'mix50hc']=i16(.5*h+.5*y)
    np.savez_compressed(f'{OUT}/hc_part{part(f)}.npz',**A); say('hc part',part(f),len(K),'clips | RTF',round(th/ta,3),'|',round(time.time()-T0),'s')
if g==0 and os.environ.get('VT_SKIPCHK')!='1':   # how much do the model variants differ? (30 clips)
    try:
        z=np.load(F[0]); K=[k for k in z.files if k.endswith('_noisy')][:LIM or 30]; Y=[z[k].astype('float32')/32767 for k in K]; R={mode:[run(hc,y) for y in Y]}
        for v,d in(('fp32',dev),('int8','cpu')):
            if v in R: continue
            t=time.time(); m=make(v,d); R[v]=[run(m,y) for y in Y]; say('check',v,m.active_provider,round(time.time()-t),'s'); del m
        sdr=lambda a,b:10*np.log10((a**2).sum()/(((a-b)**2).sum()+1e-12))
        for v in R:
            if v!='fp32': s=[sdr(a,b) for a,b in zip(R['fp32'],R[v])]; say('variant check: fp32 vs',v,'| SDR dB median',round(float(np.median(s)),1),'min',round(float(min(s)),1),'| clips',len(s))
        np.savez_compressed(OUT+'/variant_check.npz',**{f'{k}#{v}':i16(R[v][n]) for v in R for n,k in enumerate(K)})
    except Exception as e: say('variant check failed',repr(e)[:400])
del hc
def clips(f,want):
    h=np.load(f'{OUT}/hc_part{part(f)}.npz'); S={k.split('|')[0] for k in h.files}; z=np.load(f); D={k:h[k] for k in h.files}; D.update({k:z[k] for k in z.files if k.split('|')[0] in S}); return {k:v for k,v in D.items() if k.rsplit('_',1)[1] in want}
# ---------- 2. ASR (same decoding for every processing, so contrasts are within one setup)
from transformers import WhisperForConditionalGeneration as WM,WhisperProcessor as WP
def asr(src,tag,want,**kw):
    p=WP.from_pretrained(src,**kw); m=WM.from_pretrained(src,torch_dtype=torch.float16 if dev=='cuda' else torch.float32,**kw).to(dev).eval(); o=open(f'{OUT}/asr_{tag}_{g}.jsonl','w'); t=time.time(); c=0
    for f in F:
        D=clips(f,want); K=sorted(D,key=lambda k:len(D[k]))
        for a in range(0,len(K),24):
            b=K[a:a+24]; x=p.feature_extractor([D[k].astype('float32')/32768 for k in b],sampling_rate=16000,return_tensors='pt').input_features.to(dev,m.dtype)
            with torch.no_grad(): r=m.generate(x,language='vi',task='transcribe',num_beams=1,do_sample=False,max_new_tokens=225)
            for k,h in zip(b,p.batch_decode(r,skip_special_tokens=True)): o.write(json.dumps({'k':k,'hyp':h},ensure_ascii=False)+chr(10)); c+=1
        o.flush(); say(tag,'part',part(f),c,'clips',round(time.time()-t),'s')
    o.close(); del m
    if dev=='cuda': torch.cuda.empty_cache()
PHO=os.environ.get('VT_PHO') or [os.path.dirname(f) for f in glob.glob(IN+'/**/preprocessor_config.json',recursive=True) if os.path.exists(os.path.dirname(f)+'/model.safetensors')][0]
asr(PHO,'pho',('noisy','hc','mix50hc','clean'))
if os.environ.get('VT_SKIPLARGE')!='1': asr(LARGE,'large',('noisy','hc','mix50hc'),revision=LARGE_REV)
# ---------- 3. alignment of the reference text on the new clips
net,V=w2v_load(dev,os.environ.get('VT_W2V','')); out={}; bad=[]
for f in F:
    h=np.load(f'{OUT}/hc_part{part(f)}.npz')
    for k in h.files:
        r=ctc_align(net,V,h[k].astype('float32')/32767,TXT[int(k.split('|')[0])],dev)
        if r is None: bad.append(k)
        else: out[k]=r
json.dump(out,open(f'{OUT}/al_hc_{g}.json','w')); say('aligned',len(out),'failed',bad[:10],'| total',round(time.time()-T0),'s')
