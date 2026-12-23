# upload a private dataset, push a private GPU script, wait gently, download the output. usage: krun.py W data_dir data_slug kernel_dir kernel_name
import sys,os,json,time,glob; from kapi import P; from kaggle.api.kaggle_api_extended import KaggleApi,AuthMethod
W,DD,DS,KD,KN=sys.argv[1:6]; u=open(W+'/kg/.user').read().strip(); a=KaggleApi(); a.config_values.update({a.CONFIG_NAME_TOKEN:P,a.CONFIG_NAME_USER:u,a.CONFIG_NAME_AUTH_METHOD:str(AuthMethod.ACCESS_TOKEN)}); say=lambda *x:print(time.strftime('%T'),*x,flush=True)
def call(f,what):
    w=120
    while True:
        try: return f()
        except Exception as e:
            if not any(c in str(e) for c in('429','500','502','503','504')): raise
            say(what,'busy/rate limited, waiting',w,'s'); time.sleep(w); w=min(w*2,900)
if DD!='-':
    json.dump(dict(title=DS,id=f'{u}/{DS}',licenses=[{'name':'other'}]),open(DD+'/dataset-metadata.json','w')); r=call(lambda:a.dataset_create_new(DD,public=False,quiet=True,dir_mode='skip'),'dataset create'); say('dataset',getattr(r,'status',None),'error',getattr(r,'error',None))
    for k in range(40):
        time.sleep(30); s=str(call(lambda:a.dataset_status(f'{u}/{DS}'),'dataset status')); 
        if 'ready' in s.lower(): say('dataset ready'); break
    else: raise SystemExit('dataset not ready after 20 min')
code=[f for f in os.listdir(KD) if f.endswith('.py')][0]
json.dump(dict(id=f'{u}/vn-tone-{KN}',title=f'vn-tone-{KN}',code_file=code,language='python',kernel_type='script',is_private=True,enable_gpu=True,enable_internet=False,dataset_sources=[f'{u}/{DS}'],kernel_sources=[],competition_sources=[]),open(KD+'/kernel-metadata.json','w'))
r=call(lambda:a.kernels_push(KD,acc='NvidiaTeslaT4'),'push'); say('pushed version',getattr(r,'version_number',None),'error',getattr(r,'error',None),'invalid sources',getattr(r,'invalid_dataset_sources',None)); last=None
while True:
    time.sleep(90); s=str(call(lambda:a.kernels_status(f'{u}/vn-tone-{KN}'),'status').status).split('.')[-1]
    if s!=last: say('status',s); last=s
    if s in('COMPLETE','ERROR') or 'CANCEL' in s: break
o=f'{W}/kg/out_{KN}'; os.makedirs(o,exist_ok=True); call(lambda:a.kernels_output(f'{u}/vn-tone-{KN}',path=o,force=True,quiet=True),'download'); say('downloaded',len(os.listdir(o)),'files')
for f in glob.glob(o+'/*.log'):
    try: print(''.join(x['data'] for x in json.load(open(f)))[-3500:])
    except Exception as e: print('log unreadable',e)
