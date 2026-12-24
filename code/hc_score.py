# HarmoChrono on the 500 test sentences: WER for three recognisers (docs/04_harmochrono.md, plan of 2026-12-24).
# usage: hc_score.py <repo root> <work dir>   (run from the repo's code/ folder; tone accuracy comes from tscore_own.py W hc)
import sys,re,glob; ROOT,WK=sys.argv[1],sys.argv[2]; sys.argv=['x',ROOT]
exec(open(sys.path[0]+'/ana.py').read().split('rows=[]')[0])
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
L=pd.read_csv(ROOT+'/results/list_500.csv'); REF=[cl(t) for t in L.txt]; KG=WK+'/kg/out_hc500'
def rd(pat):
    H={}
    for f in sorted(glob.glob(pat)):
        for l in open(f,encoding='utf-8'): r=json.loads(l); H[r['k']]=r['hyp']
    return H
ZIP={};PHL={}
for l in open(ROOT+'/results/results_500.jsonl',encoding='utf-8'): r=json.loads(l); k=f"{r['i']}|{r['noise']}_{r['snr']}_{r['proc']}"; ZIP[k]=r['hyp']; PHL[k]=r['pho']
ZIP.update(rd(WK+'/t2/hc_zip.*.jsonl')); PHK=rd(KG+'/asr_pho_*.jsonl'); LGK=rd(KG+'/asr_large_*.jsonl'); LGO=rd(ROOT+'/results/whisper_large_v3_500.jsonl')
def frame(H):
    rows=[]
    for k,h in H.items():
        i,c=k.split('|'); i=int(i); nz,sn,p=c.split('_'); o,ins=ali(REF[i],cl(h)); e=sum(a!=b for a,b in o)+ins; rows.append(dict(i=i,corpus=L.corpus[i],spk=L.spk[i],noise=nz,snr=int(sn),proc=p,e=e,cap=min(e,len(o)),n=len(o)))
    return pd.DataFrame(rows)
I=np.arange(500); B=np.random.default_rng(0).integers(500,size=(5000,500))
def report(name,H,procs,contrasts,m='e'):
    d=frame(H); d=d[d.proc.isin(procs+['clean'])]; g=d.groupby(['noise','snr','proc'])[[m,'n']].sum(); print(f'\n===== {name}: WER %'+(' (capped at 100% per sentence)' if m=='cap' else ''),'| clips',len(d)); print((100*g[m]/g.n).unstack().reindex(columns=['clean']+procs).round(1).to_string())
    N=d[d.noise!='none']
    for t,x in [('pooled 4 conditions',N)]+[(f'{a} only',y) for a,y in N.groupby('noise')]+[(f'{a} {b} dB',y) for (a,b),y in N.groupby(['noise','snr'])]+[(f'corpus {c_}',y) for c_,y in N.groupby('corpus')]:
        P={p:y.groupby('i')[[m,'n']].sum().reindex(I).fillna(0).values for p,y in x.groupby('proc')}; q=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); o=lambda z:100*z[:,0].sum()/z[:,1].sum(); s=[]
        for a,b in contrasts:
            if a in P and b in P: v=q(P[a])-q(P[b]); s.append(f'{a}{"" if b=="noisy" else " minus "+b} {o(P[a])-o(P[b]):+.1f} [{np.percentile(v,2.5):+.1f},{np.percentile(v,97.5):+.1f}]')
        print(f'{t:22s} noisy {o(P["noisy"]):.1f} |',' | '.join(s))
    return d
C=[('gtcrn','noisy'),('dpdfnet2','noisy'),('hc','noisy'),('mix50','noisy'),('mix50hc','noisy'),('hc','dpdfnet2'),('mix50hc','mix50')]
report('zipformer (local, same setup as the main results)',ZIP,['noisy','gtcrn','dpdfnet2','hc','mix50','mix50hc'],C)
if PHK:
    report('PhoWhisper-small, transformers fp16 on Kaggle GPU',PHK,['noisy','hc','mix50hc'],C)
    a=frame({k:v for k,v in PHL.items() if k in PHK}); b=frame(PHK); b=b[b.proc.isin(['clean','noisy'])]; f=lambda d:(100*d.groupby('proc').e.sum()/d.groupby('proc').n.sum()).round(1).to_dict()
    print('setup check, PhoWhisper WER: main run (CTranslate2 int8, CPU)',f(a),'| this run',f(b),'| identical transcripts',sum(cl(PHL[k])==cl(PHK[k]) for k in PHK if k in PHL),'of',sum(k in PHL for k in PHK))
if LGK:
    same=[cl(LGO[k])==cl(LGK[k]) for k in LGK if k in LGO]; print('\nWhisper-large-v3 noisy clips decoded again: identical to the earlier run',sum(same),'of',len(same))
    report('Whisper-large-v3, transformers fp16 on Kaggle GPU',LGK,['noisy','hc','mix50hc'],C); report('Whisper-large-v3',LGK,['noisy','hc','mix50hc'],C,'cap')
try:
    V=json.load(open(WK+'/t2/hc_variant_zip.json')); R={}
    for k,h in V.items():
        kk,v=k.split('#'); i=int(kk.split('|')[0]); o,ins=ali(REF[i],cl(h)); R.setdefault(v,[0,0]); R[v][0]+=sum(a!=b for a,b in o)+ins; R[v][1]+=len(o)
    print('\nmodel variant check on',len(V)//len(R),'clips, zipformer WER %:',{v:round(100*e/n,1) for v,(e,n) in R.items()})
except Exception as e: print('variant check not available',repr(e)[:100])
