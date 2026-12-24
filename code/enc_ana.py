# Test M4 of docs/protocol_mechanism.md (amendment 1): tone and segments read from the recognisers' own encoder states by linear probes.
# usage: enc_ana.py <repo root> <folder with the unpacked enc_results.zip> [out folder]
import sys,os,json,glob,numpy as np; ROOT,KG=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else ROOT+'/results/mechanism'; os.makedirs(OUT,exist_ok=True); log=open(OUT+'/enc_stats.txt','w',encoding='utf-8'); J={}
def say(*a): print(*a); print(*a,file=log)
TG=['tone','onset','vowel','coda']; PR=['noisy','gtcrn','dpdfnet2','hc','mix50','mix50hc']; NM=dict(pho='PhoWhisper-small',large='Whisper-large-v3',zip='Zipformer'); B=np.random.default_rng(0).integers(500,size=(5000,500)); CW=np.zeros((5000,500),'float32')
for r in range(5000): CW[r]=np.bincount(B[r],None,500)
ci=lambda v:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]
class T:                                                       # correct syllables and syllables per sentence
    def __init__(s,ok,i): s.k=np.bincount(i,ok.astype(float),500); s.n=np.bincount(i,None,500).astype(float); s.acc=100*s.k.sum()/s.n.sum(); s.b=100*(CW@s.k)/(CW@s.n)
def dif(a,b): return dict(diff=a.acc-b.acc,ci=ci(a.b-b.b))
fm=lambda r:f"{r['diff']:+.1f} [{r['ci'][0]:+.1f},{r['ci'][1]:+.1f}]"; Z=json.load(open(KG+'/enc_zipcheck.json')); say('Zipformer: transcripts of sherpa-onnx reproduced from the extracted encoder output on',Z['same'],'of',Z['clips'],'clips'); J['zipcheck']=dict(clips=Z['clips'],same=Z['same'])
FL=sorted(glob.glob(KG+'/probe_*.npz'),key=lambda f:(f.split('_')[-2],int(f.split('_')[-1][:-4]))); LAST={}
for f in FL: m,l=os.path.basename(f)[6:-4].split('_'); LAST[m]=max(LAST.get(m,0),int(l))
ref=None
for f in FL:
    m,l=os.path.basename(f)[6:-4].split('_'); z=np.load(f); row=z['row']; cn=np.array([str(c) for c in z['conds']])[row[:,1]]; pr=np.array([c.split('_')[2] for c in cn]); nz=np.array([c.split('_')[0] for c in cn])!='none'; y=z['y']; i=row[:,0].astype(int); last=int(l)==LAST[m]
    n1=int((pr=='clean').sum()); assert all(int((cn==c).sum())==n1 for c in set(cn)); ref=ref or n1; assert ref==n1
    for tag in('nat','multi','nat100'):
        if tag not in z.files: continue
        ok=z[tag]==y; say(f'\n######## {NM[m]}, encoder layer {l}'+(' (final output)' if last else '')+f', probes trained {dict(nat="on clean and noisy clips",multi="on clean, noisy, GTCRN and DPDFNet2 clips",nat100="on clean and noisy clips, 100 steps")[tag]} | {len(set(cn))} conditions x {n1} syllables')
        for q,t in enumerate(TG):
            A={p:T(ok[(pr==p)&(nz|(p=='clean')),q],i[(pr==p)&(nz|(p=='clean'))]) for p in['clean']+PR if (pr==p).any()}; k=f'{m}|{l}|{tag}|{t}'; J[k]={p:dict(acc=a.acc,**(dif(a,A['noisy']) if p not in('clean','noisy') else {})) for p,a in A.items()}
            say(f"{t:6s} clean {A['clean'].acc:5.1f} noisy {A['noisy'].acc:5.1f} |",' | '.join(f'{p} {fm(J[k][p])}' for p in PR[1:] if p in A))
            if last:
                for c in sorted(set(cn)-{'none_99_clean'}):
                    n,s,p=c.split('_')
                    if p!='noisy': a,b=T(ok[cn==c,q],i[cn==c]),T(ok[cn==f'{n}_{s}_noisy',q],i[cn==f'{n}_{s}_noisy']); J[f'{k}|{n}|{s}|{p}']=dict(acc=a.acc,noisy=b.acc,**dif(a,b))
            if t=='tone': A0=A
            elif last:
                for p in PR[1:]:
                    if p in A: J[f'{k}|tone_minus|{p}']=r=dict(diff=(A0[p].acc-A0['noisy'].acc)-(A[p].acc-A['noisy'].acc),ci=ci((A0[p].b-A0['noisy'].b)-(A[p].b-A['noisy'].b)))
        if last:
            for p in PR[1:]:
                if f'{m}|{l}|{tag}|onset|tone_minus|{p}' in J: say(f'   {p}: change for tone minus change for',' | '.join(f"{t} {fm(J[f'{m}|{l}|{tag}|{t}|tone_minus|{p}'])}" for t in TG[1:]))
            say('   tone, DPDFNet2 minus noisy by condition:',' | '.join(f"{n} {s} dB {fm(J[f'{m}|{l}|{tag}|tone|{n}|{s}|dpdfnet2'])}" for n in('babble','env') for s in(0,5)))
say('\n######## M4 (registered): final layer, natural regime, DPDFNet2 minus noisy'); call=lambda r:'helps' if r['ci'][0]>0 else 'harms' if r['ci'][1]<0 else 'unclear'; C={}
for m in('zip','pho','large'):
    if m in LAST: C[m]={t:call(J[f'{m}|{LAST[m]}|nat|{t}']['dpdfnet2']) for t in TG}; say(f'{NM[m]:18s}',' | '.join(f"{t} {fm(J[f'{m}|{LAST[m]}|nat|{t}']['dpdfnet2'])} {C[m][t]}" for t in TG))
v={C[m]['tone'] for m in C}; J['M4']=dict(calls=C,tone='helps in all three' if v=={'helps'} else 'harms in all three' if v=={'harms'} else 'not the same in all three'); J['last']=LAST; say('tone:',J['M4']['tone'])
json.dump(J,open(OUT+'/enc_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False)
