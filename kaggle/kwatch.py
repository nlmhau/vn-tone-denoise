# wait gently for one or more Kaggle scripts (one status call per 90 s in total) and download each output when it finishes. usage: kwatch.py W name ...
import sys,os,json,time,glob; from kapi import api
W=sys.argv[1]; todo=list(sys.argv[2:]); a,u=api(); say=lambda *x:print(time.strftime('%T'),*x,flush=True)
def call(f,what):
    w=120
    while True:
        try: return f()
        except Exception as e:
            if not any(c in str(e) for c in('429','500','502','503','504')): raise
            say(what,'busy/rate limited, waiting',w,'s'); time.sleep(w); w=min(w*2,900)
last={}; n=0
while todo:
    time.sleep(90); KN=todo[n%len(todo)]; n+=1; s=str(call(lambda:a.kernels_status(f'{u}/vn-tone-{KN}'),'status').status).split('.')[-1]
    if s!=last.get(KN): say(KN,'status',s); last[KN]=s
    if s in('COMPLETE','ERROR') or 'CANCEL' in s:
        todo.remove(KN); o=f'{W}/kg/out_{KN}'; os.makedirs(o,exist_ok=True); time.sleep(20); call(lambda:a.kernels_output(f'{u}/vn-tone-{KN}',path=o,force=True,quiet=True),'download'); say(KN,'downloaded',len(os.listdir(o)),'files')
        for f in glob.glob(o+'/*.log'):
            try: print(''.join(x['data'] for x in json.load(open(f)))[-6000:],flush=True)
            except Exception as e: print('log unreadable',e)
