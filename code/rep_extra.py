# exploratory checks on the replication (not registered): WER with every recording capped at 100%, share of clips above 100%, babble apart from environmental noise. Usage: rep_extra.py <root>, prints the table kept in results/replication/rep_extra.txt
import json,csv,re,sys,unicodedata,collections
import numpy as np
R=(sys.argv[1] if len(sys.argv)>1 else '.')+'/results/replication/'; cl=lambda s:re.sub(r'[^\w\s]',' ',unicodedata.normalize('NFC',s).lower()).split()
def ed(a,b):
    d=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        p,d[0]=d[0],i
        for j,y in enumerate(b,1): p,d[j]=d[j],min(d[j]+1,d[j-1]+1,p+(x!=y))
    return d[-1]
L={r['key']:cl(r['text']) for r in csv.DictReader(open(R+'rep_list.csv',encoding='utf-8'))}
for n,f in(('zip','rep_zip.jsonl'),('pho','rep_pho_fp16.jsonl'),('whi','rep_whisper_large_v3.jsonl')):
    E=collections.defaultdict(dict); over=collections.Counter(); tot=collections.Counter()
    for l in open(R+f,encoding='utf-8'):
        q=json.loads(l); k,c=q['k'].split('|'); e=ed(L[k],cl(q['hyp'])); noise,snr,p=c.split('_')[0],c.split('_')[1],c.split('_')[-1]; E[(k.split('_')[0],noise,p)].setdefault(k,[]).append((e,len(L[k]))); over[p]+=e>len(L[k]); tot[p]+=1
    print(n,'clips over 100%:',{p:f'{100*over[p]/tot[p]:.1f}%' for p in over})
    noises=sorted({x[1] for x in E if x[0]=='R' and x[1]!='none'})
    def rate(sel,p,cap):
        num=den=0
        for no in sel:
            for v in E['R',no,p].values():
                for e,m in v: num+=min(e,m) if cap else e; den+=m
        return 100*num/den
    for lab,sel in(('all',noises),*((x,[x]) for x in noises)):
        for cap in(False,True): print('  ',n,lab,'capped' if cap else 'raw   ','noisy %.1f'%rate(sel,'noisy',cap),*[f"{p} {rate(sel,p,cap)-rate(sel,'noisy',cap):+.1f}" for p in('gtcrn','dpdfnet2','mix50')])
