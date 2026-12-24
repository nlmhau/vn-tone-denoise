# Exploratory follow-ups on the mechanism run: which consonants the probes lose or win back, and other ways of combining two versions of a recording for the tone classifier.
# usage: mech_extra.py <repo root> <folder with the unpacked mech_results.zip> [out folder]
import sys,json,os,numpy as np,pandas as pd; np.seterr(all='ignore'); ROOT,KG=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else ROOT+'/results/mechanism'; log=open(OUT+'/mech_extra.txt','w',encoding='utf-8'); J={}
def say(*a): print(*a); print(*a,file=log)
z=np.load(KG+'/mech_pred.npz'); d=pd.DataFrame(z['row'],columns=['i','c','j','tone','onset','vowel','coda']); k=pd.Series(z['conds'][d.c]).str.split('_',expand=True); d['noise'],d['snr'],d['proc']=k[0],k[1].astype(int),k[2]; names=[str(x) for x in z['names']]; TN=[str(x) for x in z['tone_names']]
CL=json.load(open(KG+'/classes.json')); I=np.sort(d.i.unique()); B=np.random.default_rng(0).integers(len(I),size=(5000,len(I))); pos=np.searchsorted(I,d.i.values); NZ=(d.noise!='none').values; proc=d.proc.values
cell=lambda ok,m:(np.bincount(pos[m],ok[m].astype(float),len(I)),np.bincount(pos[m],None,len(I)).astype(float)); acc=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); ci=lambda v:(float(np.nanpercentile(v,2.5)),float(np.nanpercentile(v,97.5)))
G=dict(onset={'stops':'p b t đ c k tr ch th q qu'.split(),'fricatives':'ph v x s d gi r kh g gh h'.split(),'nasals':'m n nh ng ngh'.split(),'lateral':['l'],'none':['']},coda={'none':[''],'nasals':'m n ng nh'.split(),'stops':'p t c ch'.split()})
say('exploratory: accuracy of the segment probes by class of consonant (variant B, boundaries from clean speech, 4 noise conditions pooled)')
for t in('onset','coda'):
    lab=np.array([str(x) for x in CL[t]]); cls=lab[d[t].values]
    for g,m in G[t].items():
        sel=np.isin(cls,m)
        for r in('nat','multi'):
            ok=z['pred_clean'][:,names.index(f'{t}_B_{r}')]==d[t].values; c0=cell(ok,sel&~NZ); a=cell(ok,sel&NZ&(proc=='noisy')); s=[]
            for p in('gtcrn','dpdfnet2','hc'):
                b=cell(ok,sel&NZ&(proc==p))
                if b[1].sum()==0: continue
                v=ci(bs(b)-bs(a)); x=acc(b)-acc(a); J[f'{t}|{g}|{r}|{p}']=dict(clean=acc(c0),noisy=acc(a),enh=acc(b),diff=x,ci=v,n=int(a[1].sum())); s.append(f'{p} {x:+.1f} [{v[0]:+.1f},{v[1]:+.1f}]')
            say(f'{t:6s}{g:11s}{r:6s} n {int(a[1].sum()):6d} clean {acc(c0):5.1f} noisy {acc(a):5.1f} |',' | '.join(s))
    say('labels outside the groups:',sorted(set(lab)-set(sum(G[t].values(),[]))))
say('\nexploratory: averaging the outputs of the frozen tone classifier C over versions of the same recording, boundaries from each version itself')
K_=['i','noise','snr','j']; P=[p for p in('noisy','gtcrn','dpdfnet2','hc','mix50') if (NZ&(proc==p)).any()]; base=d[NZ&(proc=='noisy')][K_].reset_index(drop=True); o={}
for p in P:
    q=d[NZ&(proc==p)].reset_index()[['index']+K_].merge(base.reset_index().rename(columns={'index':'o'}),on=K_).sort_values('o')
    if len(q)==len(base): o[p]=q['index'].values
Q=z['prob_own'][:,TN.index('tone_C_frozen')].astype('float32'); y=d.tone.values[o['noisy']]; ps=np.searchsorted(I,base.i.values); cc=lambda ok:(np.bincount(ps,ok.astype(float),len(I)),np.bincount(ps,None,len(I)).astype(float)); one={p:cc(Q[i].argmax(1)==y) for p,i in o.items()}
for S in(('noisy','dpdfnet2'),('noisy','hc'),('noisy','gtcrn'),('gtcrn','dpdfnet2'),('dpdfnet2','hc'),('noisy','dpdfnet2','hc'),('noisy','gtcrn','dpdfnet2','hc'),('mix50','dpdfnet2')):
    if not all(p in o for p in S): continue
    a=cc(sum(Q[o[p]] for p in S).argmax(1)==y); r=one['dpdfnet2']; v=ci(bs(a)-bs(r)); J['views|'+'+'.join(S)]=dict(acc=acc(a),diff_vs_dpdfnet2=acc(a)-acc(r),ci=v); say(f"{'+'.join(S):32s} {acc(a):.1f} | against DPDFNet2 alone ({acc(r):.1f}): {acc(a)-acc(r):+.1f} [{v[0]:+.1f},{v[1]:+.1f}]")
# do the recognisers lose the words whose onsets the probes lose?
import re,unicodedata as u; sys.path.insert(0,ROOT+'/code'); import tcommon as tc; from seglab import seg
say('\nexploratory: reference words that are wrong or missing in the transcript, by class of onset consonant (%, 4 noise conditions pooled)')
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip(); fl=np.load(ROOT+'/results/paper/asr_words.npz'); GO={x:g for g,m in G['onset'].items() for x in m}; S=[(i,n,GO[seg(b)[0]]) for i,t in enumerate(pd.read_csv(ROOT+'/results/list_500.csv').txt) for n,w in enumerate(cl(t).split()) for b,_ in [tc.sp(w)] if tc.SYL.fullmatch(b)]
si=np.array([x[0] for x in S]); sg=np.array([x[2] for x in S]); B5=np.random.default_rng(0).integers(500,size=(5000,500)); rt=lambda v,m:(np.bincount(si[m],v[m],500),4.*np.bincount(si[m],None,500))
def wrong(a,p):
    e=np.zeros(len(S))
    for c0 in('babble_0','babble_5','env_0','env_5'): D=[fl[f'{a}|{i}|{c0}_{p}'] for i in range(500)]; e+=[not D[i][w] for i,w,_ in S]
    return e
for a in('zipformer','PhoWhisper int8','PhoWhisper fp16','Whisper-large-v3'):
    N=wrong(a,'noisy')
    for p in('gtcrn','dpdfnet2','hc'):
        if f'{a}|0|env_0_{p}' not in fl.files: continue
        E=wrong(a,p); s=[]; X={}
        for g in list(G['onset'])+['rest']:
            m=sg==g if g!='rest' else sg!='nasals'; k,t=rt(E-N,m); X[g]=(100*k.sum()/t.sum(),100*k[B5].sum(1)/t[B5].sum(1)); v=ci(X[g][1])
            if g!='rest': J[f'words|{a}|{p}|{g}']=dict(noisy=100*N[m].sum()/t.sum(),enh=100*E[m].sum()/t.sum(),diff=X[g][0],ci=v); s.append(f'{g} {X[g][0]:+.1f} [{v[0]:+.1f},{v[1]:+.1f}]')
        v=ci(X['nasals'][1]-X['rest'][1]); x=X['nasals'][0]-X['rest'][0]; J[f'words|{a}|{p}|nasals minus rest']=dict(diff=x,ci=v); say(f'{a:17s}{p:9s}',' | '.join(s),f'| nasals minus the rest {x:+.1f} [{v[0]:+.1f},{v[1]:+.1f}]')
json.dump(J,open(OUT+'/mech_extra.json','w'),indent=0,default=float); log.close()
