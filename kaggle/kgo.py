# push a private Kaggle script with internet on. usage: kgo.py W name gpu|cpu source ...   (source: a dataset slug, or k:<notebook slug> for another notebook's output)
import sys,json,time; from kapi import api
W,KN,gpu=sys.argv[1:4]; DS=sys.argv[4:]; a,u=api(); KD=f'{W}/kg/{KN}'; say=lambda *x:print(time.strftime('%T'),*x,flush=True)
json.dump(dict(id=f'{u}/vn-tone-{KN}',title=f'vn-tone-{KN}',code_file=f'{KN}.py',language='python',kernel_type='script',is_private=True,enable_gpu=gpu=='gpu',enable_internet=True,dataset_sources=[f'{u}/{d}' for d in DS if not d.startswith('k:')],kernel_sources=[f'{u}/{d[2:]}' for d in DS if d.startswith('k:')],competition_sources=[]),open(KD+'/kernel-metadata.json','w')); w=120
while True:
    try: r=a.kernels_push(KD,acc='NvidiaTeslaT4' if gpu=='gpu' else None); break
    except Exception as e:
        if not any(c in str(e) for c in('429','500','502','503','504')): raise
        say('push busy/rate limited, waiting',w,'s'); time.sleep(w); w=min(w*2,900)
say('pushed version',getattr(r,'version_number',None),'| error',getattr(r,'error',None),'| invalid sources',getattr(r,'invalid_dataset_sources',None),getattr(r,'invalid_kernel_sources',None))
