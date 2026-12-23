# keep complete Whisper outputs; redo missing ones and those that hit the 6 tok/s cap, with a 20 tok/s cap
import sys,glob,json,numpy as np,sherpa_onnx as s
from tokenizers import Tokenizer
W,shard,nsh=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); tk=Tokenizer.from_file(W+'/models/wtok.json')
old={}
for f in sorted(glob.glob(W+'/whis_*.jsonl')):
    for l in open(f):
        try: r=json.loads(l); old[(r['i'],r['noise'],r['snr'],r['proc'])]=r
        except ValueError: pass
keep=[];todo=[]
for i in range(73):
    z=np.load(f'{W}/wav/{i}.npz')
    for k in z.files:
        if k=='ref': continue
        nz,sn,p=k.split('_'); r=old.get((i,nz,int(sn),p)); n=len(z[k])/16000
        if r and len(tk.encode(' '+r['hyp'].strip(),add_special_tokens=False).ids)<6*n-5: keep.append(r)
        else: todo.append((i,k))
if shard==0:
    print('keep',len(keep),'redo',len(todo),flush=True); json.dump(keep,open(W+'/whisfinal_keep.json','w'),ensure_ascii=False)
if shard<0: sys.exit()
M=f'{W}/models/sherpa-onnx-whisper-small/small'
R=s.OfflineRecognizer.from_whisper(encoder=M+'-encoder.int8.onnx',decoder=M+'-decoder.int8.onnx',tokens=M+'-tokens.txt',language='vi',task='transcribe',num_threads=1)
o=open(f'{W}/whisredo_{shard}.jsonl','w')
for i,k in todo[shard::nsh]:
    z=np.load(f'{W}/wav/{i}.npz'); nz,sn,p=k.split('_'); st=R.create_stream(); st.set_option('max_tokens_per_second','20'); st.accept_waveform(16000,z[k].astype('float32')/32768); R.decode_stream(st)
    o.write(json.dumps(dict(i=i,noise=nz,snr=int(sn),proc=p,ref=str(z['ref']),hyp=st.result.text),ensure_ascii=False)+'\n'); o.flush()
print('done',shard)
