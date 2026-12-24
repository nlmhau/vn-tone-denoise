# Transcript statistics for the paper: WER, errors by part of the syllable, and per-word correctness flags for every recogniser and processing.
# usage: paper_asr.py <repo root> [folder with mech_pho_fp16.jsonl and mech_zip_mix.jsonl]   -> results/paper/asr_clips.csv.gz, asr_words.npz, asr_stats.txt, asr_stats.json
import sys,re,json,os,functools; ROOT=sys.argv[1]; MECH=sys.argv[2] if len(sys.argv)>2 else ''; sys.argv=['x',ROOT]
exec(open(sys.path[0]+'/ana.py').read().split('rows=[]')[0])
from concurrent.futures import ProcessPoolExecutor
ON=re.compile(r'^(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdđghklmnpqrstvx])?(.*)$')
def parts(b):
    o,r=ON.match(b).groups(); k=re.search(r'(ng|nh|ch|[cmnpt])$',r); k=k.group(1) if k else ''
    return {'k':'c','q':'c','qu':'c','gh':'g','ngh':'ng'}.get(o or '',o or ''),r[:len(r)-len(k)] if k else r,k
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
L=pd.read_csv(ROOT+'/results/list_500.csv'); REF=[cl(t) for t in L.txt]
rd=lambda f:{(r:=json.loads(l))['k']:r['hyp'] for l in open(f,encoding='utf-8')}
S={'zipformer':{},'PhoWhisper int8':{}}
for l in open(ROOT+'/results/results_500.jsonl',encoding='utf-8'): r=json.loads(l); k=f"{r['i']}|{r['noise']}_{r['snr']}_{r['proc']}"; S['zipformer'][k]=r['hyp']; S['PhoWhisper int8'][k]=r['pho']
H=ROOT+'/results/harmochrono/'; S['zipformer'].update(rd(H+'zipformer_hc_500.jsonl')); S['PhoWhisper fp16']=rd(H+'pho_fp16_500.jsonl'); S['Whisper-large-v3']=rd(ROOT+'/results/whisper_large_v3_500.jsonl')
g=rd(H+'whisper_large_v3_hc_500.jsonl'); S['Whisper-large-v3'].update({k:v for k,v in g.items() if k.split('_')[-1] in('hc','mix50hc')})
P=MECH or ROOT+'/results/mechanism'
if os.path.exists(P+'/mech_pho_fp16.jsonl'):
    a=rd(P+'/mech_pho_fp16.jsonl'); b=S['PhoWhisper fp16']; c=[k for k in a if k in b]; print('PhoWhisper fp16 decoded twice: identical transcripts',sum(cl(a[k])==cl(b[k]) for k in c),'of',len(c)); S['PhoWhisper fp16']={**a,**b}
    S['zipformer'].update(rd(P+'/mech_zip_mix.jsonl'))
K=['n','err','cap','ins','dele','sub','onset','vowel','coda','tone','toneonly','segonly','segtone'] # last three (exploratory): substituted syllables with only the tone wrong, only onset/vowel/coda wrong, both
def one(a):
    k,h=a; i=int(k.split('|')[0]); o,ins=ali(REF[i],cl(h)); o=o[::-1]; q=dict.fromkeys(K,0); fl=[]
    for x,y in o:
        fl.append(x==y)
        if y is None: q['dele']+=1
        elif x!=y:
            q['sub']+=1; p,s=parts(x[0]),parts(y[0]); q['onset']+=p[0]!=s[0]; q['vowel']+=p[1]!=s[1]; q['coda']+=p[2]!=s[2]; td=x[1]!=y[1]; sd=p!=s; q['tone']+=td; q['toneonly']+=td and not sd; q['segonly']+=sd and not td; q['segtone']+=sd and td
    q.update(n=len(o),ins=ins,err=q['dele']+q['sub']+ins); q['cap']=min(q['err'],q['n']); return k,[q[z] for z in K],fl
if __name__=='__main__':
    R=[];FL={}
    with ProcessPoolExecutor(4) as ex:
        for a,h in S.items():
            for k,q,fl in ex.map(one,sorted(h.items()),chunksize=200): i,c=k.split('|'); nz,sn,p=c.split('_'); R.append([a,int(i),nz,int(sn),p]+q); FL[f'{a}|{k}']=np.array(fl,bool)
    d=pd.DataFrame(R,columns=['asr','i','noise','snr','proc']+K); O=ROOT+'/results/paper/'; os.makedirs(O,exist_ok=True); d.to_csv(O+'asr_clips.csv.gz',index=False); np.savez_compressed(O+'asr_words.npz',**FL)
    I=np.arange(500); B=np.random.default_rng(0).integers(500,size=(5000,500)); J=[]; out=open(O+'asr_stats.txt','w',encoding='utf-8')
    def say(*a): print(*a); print(*a,file=out)
    for a,x in d.groupby('asr',sort=False):
        say(f'\n===== {a}'); g=x.groupby(['noise','snr','proc'])[K].sum(); say('WER %'); say((100*g.err/g.n).unstack().round(1).to_string()); N=x[x.noise!='none']
        g=N.groupby('proc')[K].sum(); say('pooled over the noise conditions, per 100 reference words'); say((100*g[K[1:]].div(g.n,axis=0)).round(2).to_string())
        for sc,y in [('pooled',N)]+[(z,w) for z,w in N.groupby('noise')]+[(f'{z} {s}',w) for (z,s),w in N.groupby(['noise','snr'])]+[(z,w) for z,w in N.assign(c=L.corpus.values[N.i]).groupby('c')]:
            T={p:w.groupby('i')[K].sum().reindex(I).fillna(0) for p,w in y.groupby('proc')}
            for p in T:
                for m in K[1:]:
                    v=lambda t:100*t[m].values.sum()/t.n.values.sum(); r=dict(asr=a,scope=sc,proc=p,measure=m,value=v(T[p]))
                    if p not in('noisy','clean') and 'noisy' in T:
                        q=lambda t:100*t[m].values[B].sum(1)/t.n.values[B].sum(1); e=q(T[p])-q(T['noisy']); r.update(diff=v(T[p])-v(T['noisy']),lo=np.percentile(e,2.5),hi=np.percentile(e,97.5))
                    J.append(r)
        t=pd.DataFrame([r for r in J if r['asr']==a and r['scope']=='pooled' and 'diff' in r]); t['s']=[f'{x:+.1f} [{y:+.1f},{z:+.1f}]' for x,y,z in zip(t['diff'],t.lo,t.hi)]; say('difference to the noisy clips, pooled'); say(t.pivot(index='measure',columns='proc',values='s').reindex(K[1:]).to_string())
    json.dump(J,open(O+'asr_stats.json','w'),indent=0); out.close(); print('rows',len(d),'saved')
