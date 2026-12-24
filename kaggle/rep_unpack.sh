#!/bin/bash
# rep_unpack.sh <zip of the CPU notebook> <zip of the GPU notebook> <target folder>: unpacks the replication results (untrusted files: names checked, nothing executed) and copies them to the target
W=${VT_WORK:?set VT_WORK to the working folder that holds kg/}; PY=${VT_PY:-.venv/bin/python}; D=$W/kg/res_rep; rm -rf $D; mkdir -p $D "$3"
$PY -I - "$1" "$2" $D "$3" <<'P'
import sys,zipfile,os,re,json,shutil
z1,z2,D,O=sys.argv[1:5]; ok=re.compile(r'rep_[a-z0-9_]+\.(csv|csv\.gz|jsonl|json)$'); n=0
for zf in(z1,z2):
    z=zipfile.ZipFile(zf)
    for i in z.infolist():
        b=os.path.basename(i.filename)
        if b!=i.filename or not ok.fullmatch(b) or i.file_size>60e6: print('  left in the zip:',i.filename,i.file_size); continue
        assert not os.path.exists(f'{D}/{b}'),b; open(f'{D}/{b}','wb').write(z.read(i)); n+=1
print(n,'files unpacked')
for f in sorted(os.listdir(D)):
    p=f'{D}/{f}'
    if f.endswith('.jsonl'): k=[json.loads(l)['k'] for l in open(p,encoding='utf-8') if l.strip()]; assert len(k)==len(set(k)); print(f'  {f}: {len(k)} transcripts')
    elif f.endswith('.json'): json.load(open(p,encoding='utf-8')); print(f'  {f}: {os.path.getsize(p)//1024} KB')
    else: print(f'  {f}: {os.path.getsize(p)//1024} KB')
    shutil.copy(p,f'{O}/{f}')
P
du -sh "$3"
