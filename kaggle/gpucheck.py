import subprocess,time,os,glob,json,re,unicodedata as U,tarfile,csv,urllib.request
T0=time.time(); print(subprocess.run('nvidia-smi -L; nproc; free -g|head -2; df -h /kaggle/working|tail -1; ls -R /kaggle/input|head -30',shell=True,capture_output=True,text=True).stdout,flush=True)
import torch,transformers,numpy as np,soundfile as sf; print(torch.__version__,transformers.__version__,torch.cuda.device_count(),flush=True)
for u in('https://huggingface.co/api/datasets/AILAB-VNUHCM/vivos','https://huggingface.co/api/datasets/nguyendv02/ViMD_Dataset','https://github.com/k2-fsa/sherpa-onnx/releases/download/speech-enhancement-models/dpdfnet2.onnx'):
    try:
        r=urllib.request.urlopen(u,timeout=30); b=r.read(200000)
        print(u[-40:],r.status,{k:json.loads(b).get(k) for k in('gated','private')} if 'api' in u else len(b),flush=True)
    except Exception as e: print(u[-40:],repr(e)[:120],flush=True)
t=time.time(); subprocess.run('curl -sL https://storage.googleapis.com/xtreme_translations/FLEURS102/vi_vn.tar.gz | tar xz -C /tmp vi_vn/test.tsv vi_vn/audio/test',shell=True,check=True); print('fleurs',round(time.time()-t),'s',flush=True)
R=[r for r in csv.reader(open('/tmp/vi_vn/test.tsv'),delimiter='\t',quoting=csv.QUOTE_NONE) if not re.search(r'[0-9]',r[3])][:256]
A=[sf.read(f'/tmp/vi_vn/audio/test/{r[1]}',dtype='float32')[0] for r in R]; ref=[r[3] for r in R]; dur=sum(map(len,A))/16000; print('clips',len(A),'audio s',round(dur),flush=True)
n=lambda s:re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',U.normalize('NFC',s.lower()))).split()
def ed(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
from transformers import WhisperForConditionalGeneration as M,WhisperProcessor as P
pho=os.path.dirname(glob.glob('/kaggle/input/**/model.safetensors',recursive=True)[0])
for name,path in(('phowhisper-small',pho),('whisper-large-v3','openai/whisper-large-v3')):
    p=P.from_pretrained(path); m=M.from_pretrained(path,torch_dtype=torch.float16).to('cuda:0').eval(); H=[]; t=time.time()
    for i in range(0,len(A),32):
        f=p.feature_extractor(A[i:i+32],sampling_rate=16000,return_tensors='pt').input_features.to('cuda:0',torch.float16)
        with torch.no_grad(): g=m.generate(f,language='vi',task='transcribe',num_beams=1,do_sample=False,max_new_tokens=220)
        H+=p.batch_decode(g,skip_special_tokens=True)
    d=time.time()-t; e=sum(ed(n(a),n(b)) for a,b in zip(ref,H)); print(name,'s/clip',round(d/len(A),3),'WER',round(100*e/sum(len(n(a)) for a in ref),2),'mem GB',round(torch.cuda.max_memory_allocated()/1e9,1),flush=True); print(' ',H[0]); del m; torch.cuda.empty_cache()
print('total',round(time.time()-T0))
