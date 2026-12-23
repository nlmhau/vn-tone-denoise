import sys,glob,json,numpy as np,sherpa_onnx as s
W,shard,nsh=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); M=f'{W}/models/sherpa-onnx-whisper-small/small'
R=s.OfflineRecognizer.from_whisper(encoder=M+'-encoder.int8.onnx',decoder=M+'-decoder.int8.onnx',tokens=M+'-tokens.txt',language='vi',task='transcribe',num_threads=1)
o=open(f'{W}/whis_{shard}.jsonl','w')
for i in range(shard,73,nsh):
    z=np.load(f'{W}/wav/{i}.npz'); ref=str(z['ref'])
    for k in z.files:
        if k=='ref': continue
        nz,snr,p=k.split('_'); st=R.create_stream(); st.accept_waveform(16000,z[k].astype('float32')/32768); R.decode_stream(st)
        o.write(json.dumps(dict(i=i,noise=nz,snr=int(snr),proc=p,ref=ref,hyp=st.result.text),ensure_ascii=False)+'\n')
    o.flush()
print('done',shard)
