# unpacks the results of the notebooks of docs/protocol_intervention.md into results/intervention/. usage: python -I iv_unpack.py <work dir> <repo root> [job ...]     jobs: ivregion ivsource ivhc unseen sweep vico asr vimd75 level ivcross ivrobust
# Downloaded archives are data only: JSON and arrays are read, nothing in them is run. ViCocktail transcripts go to <work dir>/iv/vico_raw, not into the repository.
import sys,os,io,json,gzip,zipfile,re,subprocess,numpy as np,pandas as pd; W,R=sys.argv[1:3]; JOBS=sys.argv[3:] or ['ivregion','ivsource','ivhc','unseen','sweep','vico','asr','vimd75','level']; I=R+'/results/intervention/'; V=W+'/iv/vico_raw/'; [os.makedirs(d,exist_ok=True) for d in(I+'raw',V)]
G=lambda:json.load(open(W+'/kg/score/meta.json'))
def lines(z,pat): return [l for n in sorted(z.namelist()) if re.fullmatch(pat,n) for l in z.read(n).decode('utf-8').splitlines() if l.strip()]
def put(f,L):                                                      # one sorted, reproducible file per recogniser
    D={}
    for l in L: r=json.loads(l); assert set(r)=={'k','hyp'} and r['k'] not in D,r['k']; D[r['k']]=str(r['hyp'])
    with gzip.GzipFile(f,'wb',mtime=0) as o: [o.write((json.dumps({'k':k,'hyp':D[k]},ensure_ascii=False)+'\n').encode()) for k in sorted(D)]
    print(os.path.basename(f),len(D),'clips'); return D
arr=lambda z,n:np.load(io.BytesIO(z.read(n)),allow_pickle=False)
for j in JOBS:
    if j in('ivcross','ivrobust'):                                         # parts S and T: two notebooks, each with half of the sentences
        s=j[2:]; p=[f'{W}/kg/out_{j}{k}/interv_{s}.zip' for k in(0,1)]; assert all(map(os.path.exists,p)),j+': both halves are needed'; Z=[zipfile.ZipFile(q) for q in p]; print('==',j,[len(z.namelist()) for z in Z],'files'); [put(f'{I}raw/{s}_{a}.jsonl.gz',[l for z in Z for l in lines(z,a+r'_\d+\.jsonl')]) for a in(('zip','pho','large') if s=='cross' else ('zip','pho'))]
        a,b=[arr(z,f'tone_{s}.npz') for z in Z]; assert (a['conds']==b['conds']).all() and (a['names']==b['names']).all() and not set(a['row'][:,0])&set(b['row'][:,0]); row,pred=np.concatenate([a['row'],b['row']]),np.concatenate([a['pred'],b['pred']]); o=np.lexsort((row[:,1],row[:,2],row[:,0])); np.savez_compressed(I+f'tone_{s}.npz',row=row[o],conds=a['conds'],names=a['names'],pred=pred[o]); print('tone decisions',row.shape,'sentences',len(set(row[:,0]))); continue
    f={'ivregion':'interv_region.zip','ivsource':'interv_source.zip','ivhc':'interv_hc.zip','unseen':'unseen_results.zip'}.get(j,j+'_small.zip'); p=f'{W}/kg/out_{j}/{f}'
    if not os.path.exists(p): print(j,'not here yet'); continue
    z=zipfile.ZipFile(p); print('==',j,len(z.namelist()),'files')
    if j in('ivregion','ivsource','ivhc'):
        for a in('zip','pho') if j=='ivhc' else ('zip','pho','large'): put(f'{I}raw/{j[2:]}_{a}.jsonl.gz',lines(z,a+r'_\d+\.jsonl'))
        if j=='ivsource': a=arr(z,'tone_source.npz'); np.savez_compressed(I+'tone_source.npz',**{k:a[k] for k in a.files})
    elif j=='unseen':
        a=arr(z,'unseen_pred.npz'); np.savez_compressed(I+'unseen_pred.npz',row=a['row'],conds=a['conds'],names=a['names'],pred=a['pred'].astype('int16')); [open(I+n,'w',encoding='utf-8').write(json.dumps(json.loads(z.read(n)),ensure_ascii=False)) for n in('unseen_devlog.json',)]; json.dump(json.loads(z.read('classes.json')),open(I+'unseen_classes.json','w',encoding='utf-8'),ensure_ascii=False)
        open(W+'/iv/unseen_tracks.npz','wb').write(z.read('unseen_tracks.npz')); print(subprocess.run([sys.executable,R+'/code/iv_pitch.py',R,W+'/iv/unseen_tracks.npz',W+'/kg/score/meta.json'],capture_output=True,text=True))
    elif j=='sweep': put(I+'raw/sweep_zip.jsonl.gz',lines(z,r'sweep_zip_\d+\.jsonl')); open(I+'sweep_tone_syllables.csv.gz','wb').write(z.read('sweep_tone_syllables.csv.gz')); q=json.loads(z.read('sweep_info.json')); json.dump({k:{a:round(float(b),2) for a,b in v['info'].items()} for k,v in q.items()},open(I+'sweep_snr.json','w'))
    elif j=='vico':
        put(V+'vico_zip.jsonl.gz',lines(z,r'vico_zip_\d+\.jsonl')); q=json.loads(z.read('vico_info.json')); json.dump({k:v['ref'] for k,v in q.items()},open(V+'vico_ref.json','w',encoding='utf-8'),ensure_ascii=False)
        vid={x:f'v{n:02d}' for n,x in enumerate(sorted({v['info']['sid'][:11] for v in q.values()}))}      # numbers in place of the names of the videos
        pd.DataFrame([dict(key=k,video=vid[v['info']['sid'][:11]],snr=round(v['info']['snr'],2),sec=round(v['info']['sec'],2),f0=round(v['info']['f0'],1),pitch_range=v['info']['g'],aligned=v['info']['aligned']) for k,v in sorted(q.items())]).to_csv(I+'vico_clips.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
        m=pd.read_csv(io.BytesIO(gzip.decompress(z.read('vico_tone_syllables.csv.gz'))),dtype=dict(key=str)); m['key']=m.key.str.zfill(10); m['arm']=m.cond.str.split('_').str[2]; m['n']=1
        for c in 'ABC': m[c]=(m[c]==m.ref).astype(int)
        m.groupby(['key','arm'],as_index=False)[['n','A','B','C']].sum().to_csv(I+'vico_tone.csv.gz',index=False,compression=dict(method='gzip',mtime=0))
    elif j=='asr':
        put(I+'raw/sweep_pho.jsonl.gz',lines(z,r'asr_pho_sweep_part.*\.jsonl')); put(V+'vico_pho.jsonl.gz',lines(z,r'asr_pho_vico_part.*\.jsonl')); put(V+'vico_large.jsonl.gz',lines(z,r'asr_large_vico_part.*\.jsonl')); A=[arr(z,n) for n in sorted(z.namelist()) if n.startswith('pairs_')]; row=np.concatenate([a['rows'] for a in A]).astype(int); S=np.concatenate([a['scores'] for a in A]).astype('float64'); sg=A[0]['signals']
        g=pd.DataFrame(row,columns=['i','w','kind','cand','form']); g['r']=np.arange(len(g)); c=g.groupby(['i','w','kind','cand']).r.agg(list); X=np.stack([np.logaddexp.reduce(S[q],0) for q in c]); ix=c.index.to_frame(index=False); it=[];ref=[];riv=[]
        for k,q in ix.groupby(['i','w','kind']).groups.items(): q=np.asarray(q); o=ix.cand.values[q]==-1; assert o.sum()==1 and (~o).any(); it.append((*k,int((~o).sum()))); ref.append(X[q[o][0]]); riv.append(X[q[~o]].max(0))
        np.savez_compressed(I+'pairs_items.npz',items=np.array(it,'int16'),ref=np.array(ref,'float32'),rival=np.array(riv,'float32'),signals=sg); print('minimal pairs',len(it),'items',len(sg),'signals')
    elif j=='level': [put(f'{I}raw/level_{a}.jsonl.gz',lines(z,rf'level_{a}_.*\.jsonl')) for a in('zip','pho')]
    else: [put(f'{I}raw/vimd75_{a}.jsonl.gz',lines(z,rf'vimd75_{a}_.*\.jsonl')) for a in('zip','pho','large')]
