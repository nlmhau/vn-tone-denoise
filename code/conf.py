# decode noisy/DPDFNet2 mixes with zipformer; keep confidence + reference-free signal features
import sys,json,numpy as np,sherpa_onnx as s
W,shard,nsh=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); Z=f'{W}/models/sherpa-onnx-zipformer-vi-int8-2025-04-20'
R=s.OfflineRecognizer.from_transducer(encoder=f'{Z}/encoder-epoch-12-avg-8.int8.onnx',decoder=f'{Z}/decoder-epoch-12-avg-8.onnx',joiner=f'{Z}/joiner-epoch-12-avg-8.int8.onnx',tokens=f'{Z}/tokens.txt',num_threads=1)
o=open(f'{W}/conf_{shard}.jsonl','w'); db=lambda a:10*np.log10((a**2).mean()+1e-10)
for i in range(shard,73,nsh):
    z=np.load(f'{W}/wav/{i}.npz')
    for q in('env_0','env_5','babble_0','babble_5'):
        y=z[q+'_noisy'].astype('float32')/32768; e=z[q+'_dpdfnet2'].astype('float32')/32768; r=y-e
        L=len(y)//400*400; fe=10*np.log10((e[:L].reshape(-1,400)**2).mean(1)+1e-10); fr=10*np.log10((r[:L].reshape(-1,400)**2).mean(1)+1e-10)
        ft=[db(e)-db(r),fr.std(),fe.std(),np.percentile(fe,95)-np.percentile(fe,10),float((fe>fr).mean()),float(np.corrcoef(fe,fr)[0,1])]
        nz,sn=q.split('_')
        for a in(0,.25,.5,.75,1):
            st=R.create_stream(); st.accept_waveform(16000,(a*e+(1-a)*y).astype('float32')); R.decode_stream(st); t=st.result
            lp=getattr(t,'ys_log_probs',None); lp=list(lp) if lp is not None else []
            o.write(json.dumps(dict(i=i,noise=nz,snr=int(sn),a=a,ref=str(z['ref']),hyp=t.text,lp=float(np.mean(lp)) if lp else None,ntok=len(t.tokens),dur=len(y)/16000,ft=[float(v) for v in ft]),ensure_ascii=False)+'\n')
