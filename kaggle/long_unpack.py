# long_unpack.py <repo root> <folder with out_<notebook>/> <notebook> ...: stores the raw files of the long training runs (amendments 9 and 10) in the repository. Downloaded files are data only: names are checked, nothing is executed.
#   long<r>a, long<r>b -> results/mechanism/long/run<r>; ftmx -> own_ftm_s<r>_u4000 to long/run<r>, own_ftm_s<r>_u1000 to two/run<r>
import sys,zipfile,os,re,json,gzip
RR,KG=sys.argv[1:3]; M=RR+'/results/mechanism'; bad=0
def gz(p,b): os.makedirs(os.path.dirname(p),exist_ok=True); g=gzip.GzipFile(p,'wb',mtime=0); g.write(b); g.close()
def new(p,b,packed):          # an existing file must have the same content
    old=(gzip.open(p).read() if packed else open(p,'rb').read()) if os.path.exists(p) else None
    if old is not None: assert old==b,('another version of this file is there already',p); return
    (gz if packed else (lambda q,x:(os.makedirs(os.path.dirname(q),exist_ok=True),open(q,'wb').write(x))))(p,b)
for nb in sys.argv[3:]:
    m=re.fullmatch(r'long(\d)([ab])|(ftmx)',nb); assert m,nb; r,h=(m[1],m[2]) if m[1] else ('0','x'); D=f'{KG}/out_{nb}'; f=[x for x in('joint_results.zip','joint_partial.zip') if os.path.exists(f'{D}/{x}')][0]; z=zipfile.ZipFile(f'{D}/{f}'); print(f'== {nb}: {f}'); G={}; bad+=f!='joint_results.zip'
    for i in z.infolist():
        b=i.filename; k=re.fullmatch(r'(own|log)_([a-z]+)(?:_s(\d)_u(\d+))?(?:_(\d+))?\.(jsonl|json)|chk_0\.jsonl',b)
        if not k or i.file_size>60e6: print('   left in the zip:',b[:60],i.file_size); continue
        G.setdefault((k[1] or 'chk',k[2],k[3],k[4]),[]).append((int(k[5] or 0),z.read(i)))
    for (kind,arm,s,u),q in sorted(G.items(),key=str):
        assert len({n for n,_ in q})==len(q); b=b''.join(x if x.endswith(b'\n') or kind=='log' else x+b'\n' for _,x in sorted(q)); dst=f"{M}/{'long' if u in(None,'4000') else 'two'}/run{s or r}"
        if kind=='chk': [new(f'{M}/{d_}/chk_{h}.jsonl.gz',b,1) for d_ in(['long/run0','two/run0'] if h=='x' else [f'long/run{r}'])]; print('   check clips',len(b.splitlines())); continue
        if kind=='log': l=json.loads(b); print('  ',arm,'seed',l.get('seed'),'updates',len(l.get('loss',[])),'| skipped:' if l.get('skipped') else '',l.get('skipped','')); assert l['seed']==int(s or r) and (l.get('skipped') or len(l['loss'])==int(u or 4000)),(nb,arm); new(f'{dst}/log_{arm}.json',b,0); continue
        K=[json.loads(x)['k'] for x in b.splitlines()]; assert len(K)==len(set(K)); print('  ',arm,'transcripts',len(K),'parts',len(q),'->',dst.replace(RR,'.')); new(f'{dst}/own_{arm}.jsonl.gz',b,1)
    s=open([x for x in(f'{D}/{nb}.log',f'{D}/{nb}.txt') if os.path.exists(x)][0],encoding='utf-8',errors='replace').read()          # .txt: fetched by kfetch2.py
    try: s=''.join(x['data'] for x in json.loads(s))
    except Exception: pass
    o=[x[:600] for x in s.split('\n') if re.match(r'\[\d\d:\d\d:\d\d (gpu|cpu)\d\]|\[ *\d+s\] (exit|packed|pieces|gate|files|audio|versions)',x)]
    for d_ in(['long/run0','two/run0'] if h=='x' else [f'long/run{r}']): new(f'{M}/{d_}/notebook_{h}.txt',('\n'.join(o)+'\n').encode(),0)
    t='\n'.join(o); g=lambda p:sorted(set(re.findall(p,t))); print('   exit codes',g(r'exit codes (\[.*?\])'),'| pieces',g(r'pieces of the training clips (\d+)'),'| training clips',g(r'training clips (\d+ dev \d+ hours [\d.]+)'),'| versions',g(r'versions (.*)')[:1])
    bad+=any(int(v) for x in g(r'exit codes \[(.*?)\]') for v in x.split(','))
    for (w,a) in sorted(set(re.findall(r'(gpu\d)\] (\w+) update \d+ loss',t))):          # the loss scale doubles after 2,000 updates; a lower value means that an update was skipped
        q=[(int(n),float(c)) for n,c in re.findall(rf'{w}\] {a} update (\d+) loss .*? scale ([\d.]+)',t)]; low=[x for x in q if x[1]<(4096 if x[0]<2000 else 8192 if x[0]<4000 else 16384)]; print(f'   {w} {a}: loss scale at the last printed update {q[-1]}, lower than without skipped updates at',low or 'no point')
print('PROBLEMS' if bad else 'all notebooks complete')
