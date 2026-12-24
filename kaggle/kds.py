# create a private Kaggle dataset from a flat folder and wait until it is ready. usage: kds.py W folder slug
import sys,json,time; from kapi import api
W,DD,DS=sys.argv[1:4]; a,u=api(); say=lambda *x:print(time.strftime('%T'),*x,flush=True)
def call(f,what):
    w=120
    while True:
        try: return f()
        except Exception as e:
            if not any(c in str(e) for c in('429','500','502','503','504')): raise
            say(what,'busy/rate limited, waiting',w,'s'); time.sleep(w); w=min(w*2,900)
json.dump(dict(title=DS,id=f'{u}/{DS}',licenses=[{'name':'other'}]),open(DD+'/dataset-metadata.json','w')); r=call(lambda:a.dataset_create_new(DD,public=False,quiet=True,dir_mode='skip'),'dataset create'); say('dataset',getattr(r,'status',None),'error',getattr(r,'error',None))
for k in range(20):
    time.sleep(60); s=str(call(lambda:a.dataset_status(f'{u}/{DS}'),'dataset status'))
    if 'ready' in s.lower(): say('dataset ready'); break
else: raise SystemExit('dataset not ready after 20 min')
