# Kaggle GPU script (built by kbuild.py: WORKER + TEXTS + this file). HarmoChrono as a third enhancer on the 500 test sentences.
# Needs internet (pip + Hugging Face), the private audio dataset and the private PhoWhisper-small dataset.
import subprocess,sys,os,glob
HC_GIT='https://github.com/vovanphuc/HarmoChrono'; HC_COMMIT='22514d9b221d509b3465a2f096ffed777409d59d'; OUT=os.environ.get('VT_OUT','/kaggle/working'); LOCAL=os.environ.get('VT_LOCAL')=='1'
def sh(c):
    r=subprocess.run(c,shell=True,capture_output=True,text=True); print('$',c[:150],'-> exit',r.returncode,'|',(r.stdout+r.stderr).strip()[-700:],flush=True); return r.returncode
if not LOCAL:
    sh(f'{sys.executable} -m pip install -q --no-deps "git+{HC_GIT}@{HC_COMMIT}"')
    if sh(f'{sys.executable} -c "import onnxruntime as o,sys; sys.exit(0 if \'CUDAExecutionProvider\' in o.get_available_providers() else 1)"'): sh(f'{sys.executable} -m pip uninstall -y -q onnxruntime; {sys.executable} -m pip install -q onnxruntime-gpu')
    sh(f'nvidia-smi -L; {sys.executable} -c "import onnxruntime as o,torch,transformers,numpy,harmochrono; print(o.__version__,o.get_available_providers(),torch.__version__,transformers.__version__,numpy.__version__)"')
    from huggingface_hub import snapshot_download as s,hf_hub_download as h
    s('openai/whisper-large-v3',revision='06f233fe06e710322aca913c1bc4249a0d71fce1',allow_patterns=['*.json','*.txt','model.safetensors'])
    for f in('config.json','pytorch_model.bin','vocab.json'): h('nguyenvulebinh/wav2vec2-base-vietnamese-250h',f,revision='69e9000591623e5a4fc2f502407860bcdc0de0b2')
tmp=os.environ.get('VT_TMP','/tmp'); open(tmp+'/w.py','w',encoding='utf-8').write(WORKER); open(tmp+'/texts.json','w',encoding='utf-8').write(TEXTS); os.environ['VT_TXT']=tmp+'/texts.json'
import torch; NG=1 if LOCAL else max(1,torch.cuda.device_count()); print('workers',NG,flush=True)
q=[subprocess.Popen([sys.executable,tmp+'/w.py',str(g),str(NG)]) for g in range(NG)]; rc=[x.wait() for x in q]; print('exit codes',rc)
for f in sorted(glob.glob(OUT+'/*')): print(os.path.getsize(f)//1024,'KB',os.path.basename(f))
assert not any(rc)
