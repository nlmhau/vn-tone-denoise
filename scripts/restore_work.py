"""Put committed results/features where the analysis scripts expect them (work/). Never overwrites a newer local file."""
import os,glob,json,lzma,pickle,shutil
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W=os.path.join(R,'work'); os.makedirs(W+'/big',exist_ok=True)
for n in('res','mix','pho','conf','adev','atz','atp'):
    d=f'{W}/{n}_all.jsonl'
    if not os.path.exists(d) and not glob.glob(f'{W}/{n}_[0-9].jsonl'): shutil.copy(f'{R}/results/{n}_all.jsonl',d)
d=W+'/whisfinal_keep.json'
if not os.path.exists(d): json.dump([json.loads(l) for l in open(R+'/results/whisper_small_all.jsonl',encoding='utf-8') if l.strip()],open(d,'w',encoding='utf-8'),ensure_ascii=False)
for n in('tone','mixf','atf'):
    d=f'{W}/{n}_all.pkl'
    if not os.path.exists(d) and not glob.glob(f'{W}/{n}_[0-9].pkl'):
        with lzma.open(f'{R}/features/{n}_all.pkl.xz') as h, open(d,'wb') as o: shutil.copyfileobj(h,o)
if not os.path.exists(W+'/big/list.csv'): shutil.copy(R+'/results/list_500.csv',W+'/big/list.csv')
b=R+'/features/big500.pkl.xz'   # present once the 500-sentence run is finished
if os.path.exists(b) and not glob.glob(W+'/big/*.pkl'):
    with lzma.open(b) as h: D=pickle.load(h)
    for i,(rows,pho) in D.items(): pickle.dump(rows,open(f'{W}/big/{i}.pkl','wb')); json.dump(pho,open(f'{W}/big/{i}.pho.json','w',encoding='utf-8'),ensure_ascii=False)
print('work/ restored')
