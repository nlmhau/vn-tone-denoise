import sys,json,time,numpy as np,os
from faster_whisper import WhisperModel
W,shard,nsh,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
M=WhisperModel(W+'/models/phow_ct2',device='cpu',compute_type='int8',cpu_threads=1)
o=open(f'{W}/pho_{shard}.jsonl','w'); T=time.time(); c=0
for i in range(shard,N,nsh):
    z=np.load(f'{W}/wav/{i}.npz'); A={k:z[k].astype('float32')/32768 for k in z.files if k!='ref'}
    for q in('env_0','env_5','babble_0','babble_5'):
        for a in(.5,.75): A[f'{q}_mix{int(a*100)}']=a*A[q+'_dpdfnet2']+(1-a)*A[q+'_noisy']
    for k,x in A.items():
        nz,sn,p=k.split('_')
        s,_=M.transcribe(x,language='vi',beam_size=1,temperature=0,condition_on_previous_text=False,without_timestamps=True,no_speech_threshold=None,log_prob_threshold=None,compression_ratio_threshold=None)
        o.write(json.dumps(dict(i=i,noise=nz,snr=int(sn),proc=p,ref=str(z['ref']),hyp=' '.join(t.text for t in s)),ensure_ascii=False)+'\n'); c+=1
    o.flush()
print('done',shard,c,round((time.time()-T)/c,2),'s/clip')
