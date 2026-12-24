# build the two single-file Kaggle scripts. usage: kbuild.py <work dir> <repo root>
import sys,os,json,pandas as pd; W,R=sys.argv[1:3]; K=R+'/kaggle/'
T=pd.read_csv(R+'/results/list_500.csv').txt.tolist(); assert len(T)==500; TX='TEXTS='+repr(json.dumps(T,ensure_ascii=False))+'\n'; ka=open(K+'kalign.py',encoding='utf-8').read()
for n in('align500','hc500'): os.makedirs(f'{W}/kg/{n}',exist_ok=True)
open(f'{W}/kg/align500/align500.py','w',encoding='utf-8').write(ka+TX+open(K+'align500_body.py',encoding='utf-8').read())
open(f'{W}/kg/hc500/hc500.py','w',encoding='utf-8').write('WORKER='+repr(ka+open(K+'hc500_worker.py',encoding='utf-8').read())+'\n'+TX+open(K+'hc500_main.py',encoding='utf-8').read())
for n in('align500','hc500'): f=f'{W}/kg/{n}/{n}.py'; compile(open(f,encoding='utf-8').read(),f,'exec'); print(f,os.path.getsize(f)//1024,'KB')
