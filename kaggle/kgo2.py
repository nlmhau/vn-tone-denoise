# push a private Kaggle script with internet on, for one of the accounts of the project team. usage: kgo2.py W name gpu|cpu source ...
#   source: a dataset slug, k:<notebook slug> (output of a notebook of the pushing account), or kA:<notebook slug> (output of a notebook of the first account that is shared with the pushing account)
#   VT_KUSER: file in W/kg that holds the name of the pushing account (default .user, the first account)
#   VT_KHOST=www: the calls go to www.kaggle.com (where the proxy adds the key of the first account); default api.kaggle.com
# The key is never here: the network proxy adds it. Before the push the program checks that the key on that address belongs to the expected account.
import sys,os,json,time
import kagglesdk.kaggle_env as KE
if os.environ.get('VT_KHOST')=='www': KE._env_to_endpoint[KE.KaggleEnv.PROD]='https://www.kaggle.com/api'
from kapi import P,user; from kaggle.api.kaggle_api_extended import KaggleApi,AuthMethod
W,KN,gpu=sys.argv[1:4]; DS=sys.argv[4:]; rd=lambda f:open(f'{W}/kg/{f}').read().strip(); u=rd(os.environ.get('VT_KUSER','.user')); uA=rd('.user'); say=lambda *x:print(time.strftime('%T',time.gmtime()),*x,flush=True)
def call(f):
    w=120
    while True:
        try: return f()
        except Exception as e:
            if not any(c in str(e) for c in('429','500','502','503','504')): raise
            say('busy/rate limited, waiting',w,'s'); time.sleep(w); w=min(w*2,900)
# The check asks for the list of notebooks, which Kaggle often answers with 429. VT_KCHECK=0 leaves it out: a push names its owner, so Kaggle refuses it if the key belongs to another account.
if os.environ.get('VT_KCHECK','1')!='0': who=call(user); assert who==u,'the key on this address belongs to another account than the expected one'
if KN=='-': say('account check passed'); sys.exit()
a=KaggleApi(); a.config_values.update({a.CONFIG_NAME_TOKEN:P,a.CONFIG_NAME_USER:u,a.CONFIG_NAME_AUTH_METHOD:str(AuthMethod.ACCESS_TOKEN)}); KD=f'{W}/kg/{KN}'
json.dump(dict(id=f'{u}/vn-tone-{KN}',title=f'vn-tone-{KN}',code_file=f'{KN}.py',language='python',kernel_type='script',is_private=True,enable_gpu=gpu=='gpu',enable_internet=True,dataset_sources=[f'{u}/{d}' for d in DS if ':' not in d],kernel_sources=[f'{u}/{d[2:]}' for d in DS if d.startswith('k:')]+[f'{uA}/{d[3:]}' for d in DS if d.startswith('kA:')],competition_sources=[]),open(KD+'/kernel-metadata.json','w'))
r=call(lambda:a.kernels_push(KD,acc='NvidiaTeslaT4' if gpu=='gpu' else None))
say('pushed version',getattr(r,'version_number',None),'| error',getattr(r,'error',None),'| invalid sources',getattr(r,'invalid_dataset_sources',None),getattr(r,'invalid_kernel_sources',None))
