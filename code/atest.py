import sys,pickle; sys.path.insert(0,sys.path[0]); W=sys.argv[1]
exec(open(sys.path[0]+'/tone.py').read().split('sel=set(t.id)')[0]); from adapt import Mixer,CFG
from faster_whisper import WhisperModel
PH=WhisperModel(W+'/models/phow_ct2',device='cpu',compute_type='int8',cpu_threads=1)
def pho(x): return ' '.join(q.text for q in PH.transcribe(x,language='vi',beam_size=1,temperature=0,condition_on_previous_text=False,without_timestamps=True,no_speech_threshold=None,log_prob_threshold=None,compression_ratio_threshold=None)[0])
C=['fixed_0.5','tfsnr_0.5_0.9_up','band2000_0.75_0.5','fixed_0.75']; oz=open(f'{W}/atz_{shard}.jsonl','w'); op=open(f'{W}/atp_{shard}.jsonl','w'); F=[]
for i,r in t.iterrows():
    if i%nsh!=shard: continue
    z=np.load(f'{W}/wav/{i}.npz'); assert str(z['ref'])==r.txt; P=(65,350) if r.g=='MALE' else (100,500)
    S=syl(z['none_99_clean'].astype('float32')/32768,r.txt); lab=[q[2] for q in S]
    for q in('env_0','env_5','babble_0','babble_5'):
        y,e=[z[f'{q}_{k}'].astype('float32')/32768 for k in('noisy','dpdfnet2')]; m=Mixer(y,e,r.g=='MALE'); nz,sn=q.split('_')
        for c in C:
            x=m(CFG[c]); b=dict(i=int(i),noise=nz,snr=int(sn),proc=c,ref=r.txt)
            oz.write(json.dumps({**b,'hyp':asr(x)},ensure_ascii=False)+'\n'); F.append((i,nz,int(sn),c,feats(x,S,*P),lab))
            if c in C[:2]: op.write(json.dumps({**b,'hyp':pho(x)},ensure_ascii=False)+'\n')
    oz.flush();op.flush()
pickle.dump(F,open(f'{W}/atf_{shard}.pkl','wb')); print('done',shard)
