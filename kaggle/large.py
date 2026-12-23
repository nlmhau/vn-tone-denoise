import subprocess,sys,time
open('/tmp/w.py','w').write('''
import sys,glob,json,time,numpy as np,torch,logging,transformers; transformers.logging.set_verbosity_error()
from transformers import WhisperForConditionalGeneration as M,WhisperProcessor as P
g=int(sys.argv[1]); n='openai/whisper-large-v3'; p=P.from_pretrained(n); m=M.from_pretrained(n,torch_dtype=torch.float16).to(f'cuda:{g}').eval(); o=open(f'/kaggle/working/large_{g}.jsonl','w'); t=time.time(); c=0
F=sorted({f.split('/')[-1]:f for f in glob.glob('/kaggle/input/**/part*',recursive=True) if f.endswith('.npz')}.values()); assert len(F)==10,F
for f in F[g::2]:
    z=np.load(f); K=sorted(z.files,key=lambda k:len(z[k]))
    for a in range(0,len(K),24):
        b=K[a:a+24]; x=p.feature_extractor([z[k].astype('float32')/32768 for k in b],sampling_rate=16000,return_tensors='pt').input_features.to(f'cuda:{g}',torch.float16)
        with torch.no_grad(): r=m.generate(x,language='vi',task='transcribe',num_beams=1,do_sample=False,max_new_tokens=225)
        for k,h in zip(b,p.batch_decode(r,skip_special_tokens=True)): o.write(json.dumps({'k':k,'hyp':h},ensure_ascii=False)+chr(10)); c+=1
    o.flush(); print(g,f[-9:],c,round(time.time()-t),'s',flush=True)
''')
print(subprocess.run('ls -R /kaggle/input | head -30; python -c "from huggingface_hub import snapshot_download as s; s(\'openai/whisper-large-v3\',allow_patterns=[\'*.json\',\'*.txt\',\'model.safetensors\'])" 2>&1 | tail -1',shell=True,capture_output=True,text=True).stdout,flush=True)
q=[subprocess.Popen([sys.executable,'/tmp/w.py',str(g)]) for g in(0,1)]; rc=[x.wait() for x in q]; print('exit codes',rc); assert rc==[0,0]
