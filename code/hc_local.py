# after the Kaggle run: zipformer transcripts and tone frames for the HarmoChrono clips (hc, mix50hc). usage: hc_local.py W shard nshards [dir with hc_part*.npz]
import sys,glob,json,time,pickle,numpy as np,pandas as pd,sherpa_onnx as s; import tcommon as c
W,sh,ns=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); IN=sys.argv[4] if len(sys.argv)>4 else W+'/kg/out_hc500'; Z=f'{W}/models/sherpa-onnx-zipformer-vi-int8-2025-04-20'
R=s.OfflineRecognizer.from_transducer(encoder=f'{Z}/encoder-epoch-12-avg-8.int8.onnx',decoder=f'{Z}/decoder-epoch-12-avg-8.onnx',joiner=f'{Z}/joiner-epoch-12-avg-8.int8.onnx',tokens=f'{Z}/tokens.txt',num_threads=1)
def asr(x): st=R.create_stream(); st.accept_waveform(16000,x); R.decode_stream(st); return st.result.text
G=pd.read_csv(W+'/t2/test.csv').g.tolist(); o=open(f'{W}/t2/hc_zip.{sh}.jsonl','w'); F={}; t=time.time(); n=0
for f in sorted(glob.glob(IN+'/hc_part*.npz')):
    z=np.load(f)
    for k in z.files:
        i=int(k.split('|')[0])
        if i%ns!=sh: continue
        y=z[k].astype('float32')/32767; o.write(json.dumps({'k':k,'hyp':asr(y)},ensure_ascii=False)+'\n'); F.setdefault(i,{})[k.split('|')[1]]=c.frames(y,G[i]); n+=1
        if n%100==0: o.flush(); print(time.strftime('%T'),'shard',sh,n,'clips',round(time.time()-t),'s',flush=True)
o.close(); pickle.dump(F,open(f'{W}/t2/f_hc.{sh}.pkl','wb'))
if sh==0 and glob.glob(IN+'/variant_check.npz'):   # the same 30 clips through three model variants
    z=np.load(IN+'/variant_check.npz'); json.dump({k:asr(z[k].astype('float32')/32767) for k in z.files},open(W+'/t2/hc_variant_zip.json','w'),ensure_ascii=False)
print('done',sh,n,'clips',round(time.time()-t),'s')
