# batched PhoWhisper; resumable (one json per sentence)
import sys,os,json,time,numpy as np,ctranslate2 as c; from concurrent.futures import ThreadPoolExecutor
from faster_whisper import WhisperModel; from faster_whisper.audio import pad_or_trim; from faster_whisper.tokenizer import Tokenizer
W,LIM=sys.argv[1],int(sys.argv[2]); M=WhisperModel(W+'/models/phow_ct2',device='cpu',compute_type='int8',cpu_threads=1,num_workers=4); tk=Tokenizer(M.hf_tokenizer,True,task='transcribe',language='vi'); pr=list(tk.sot_sequence)+[tk.no_timestamps]
def one(i):
    o=f'{W}/big/{i}.pho.json'
    if os.path.exists(o) or not os.path.exists(f'{W}/big/{i}.pkl'): return 0
    z=np.load(f'{W}/big/{i}.npz'); K=z.files; H={}
    for a in range(0,len(K),5):
        b=K[a:a+5]; f=np.stack([pad_or_trim(M.feature_extractor(z[k].astype('float32')/32768)) for k in b]).astype('float32')
        for k,r in zip(b,M.model.generate(c.StorageView.from_array(f),[pr]*len(b),beam_size=1,max_length=225)): H[k]=tk.decode([t for t in r.sequences_ids[0] if t<tk.eot])
    json.dump(H,open(o+'.tmp','w'),ensure_ascii=False); os.rename(o+'.tmp',o); return len(K)
T=time.time()
with ThreadPoolExecutor(4) as ex: n=sum(ex.map(one,range(LIM)))
print('pho done',n,'clips',round((time.time()-T)/max(n,1),2),'s/clip')
