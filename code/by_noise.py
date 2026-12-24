# Exploratory: the main effects of enhancement separately for babble and for environmental sound (0 and 5 dB pooled within each).
# Added after an independent reading of the draft had pointed out that the pooled segment probes hide opposite changes. No hypothesis was fixed in advance.
# usage: by_noise.py <repo root>. Reads results/mechanism/mech_pred.npz, results/mechanism/enc/probe_*.npz, results/paper/asr_stats.json, results/paper/asr_clips.csv.gz; writes results/mechanism/by_noise.{txt,json}
import sys,json,numpy as np; R=sys.argv[1]; O=R+'/results/mechanism/by_noise'; log=open(O+'.txt','w',encoding='utf-8'); J={}
def say(*a): print(*a); print(*a,file=log)
TG=('tone','onset','vowel','coda'); E3=('gtcrn','dpdfnet2','hc'); G={'pooled':('babble_0','babble_5','env_0','env_5'),'babble':('babble_0','babble_5'),'env':('env_0','env_5')}
ci=lambda v:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]; f=lambda q:f'{q["diff"]:+.1f} [{q["ci"][0]:+.1f},{q["ci"][1]:+.1f}]'
class Boot:                                                     # accuracy per set of conditions, with 5,000 resamples of the sentences (seed 0)
    def __init__(s,i,cond): s.I=np.sort(np.unique(i)); s.pos=np.searchsorted(s.I,i); s.cond=cond; s.B=np.random.default_rng(0).integers(len(s.I),size=(5000,len(s.I)))
    def acc(s,ok,cs):
        m=np.isin(s.cond,cs); x=np.bincount(s.pos[m],ok[m].astype(float),len(s.I)); n=np.bincount(s.pos[m],None,len(s.I)).astype(float); return np.r_[100*x.sum()/n.sum(),100*x[s.B].sum(1)/n[s.B].sum(1)]
D=lambda a,b:dict(diff=float((a-b)[0]),ci=ci((a-b)[1:]))
z=np.load(R+'/results/mechanism/mech_pred.npz'); row=z['row']; cn=np.array([str(x) for x in z['conds']]); names=[str(x) for x in z['names']]; b=Boot(row[:,0].astype(int),cn[row[:,1]])
say('######## tone and segment classifiers (input: acoustic features), boundaries from clean speech. Change in points against the noisy clips [95% interval over sentences]')
for reg in('nat','multi'):
    for var in('B','C'):
        N={t:n for t in TG for n in(f'{t}_{var}_{reg}',f'{t}_{var}_frozen') if n in names and not(reg=='nat' and n.endswith('frozen'))}
        if len(N)<4: continue
        OK={t:z['pred_clean'][:,names.index(n)]==row[:,3+TG.index(t)] for t,n in N.items()}; cl={t:b.acc(OK[t],['none_99_clean']) for t in TG}
        for g,cs in G.items():
            y={t:b.acc(OK[t],[c+'_noisy' for c in cs]) for t in TG}
            for p in E3:
                e={t:b.acc(OK[t],[f'{c}_{p}' for c in cs]) for t in TG}; ch={t:D(e[t],y[t]) for t in TG}; sh={t:100*(e[t]-y[t])/(cl[t]-y[t]) for t in TG}
                q=dict(change=ch,noisy={t:float(y[t][0]) for t in TG},share={t:dict(v=float(sh[t][0]),ci=ci(sh[t][1:])) for t in TG},tone_minus={t:D(sh['tone'],sh[t]) for t in TG[1:]}); J[f'acoustic|{var}|{reg}|{g}|{p}']=q
                say(f'{var} {reg:5s} {g:6s} {p:8s}',' | '.join(f'{t} {f(ch[t])}' for t in TG)); say(f'{"":24s}share of the loss recovered, %:',' | '.join(f'{t} {sh[t][0]:.0f} [{ci(sh[t][1:])[0]:.0f},{ci(sh[t][1:])[1]:.0f}]' for t in TG),'| tone minus',' | '.join(f'{t} {q["tone_minus"][t]["diff"]:+.0f} [{q["tone_minus"][t]["ci"][0]:+.0f},{q["tone_minus"][t]["ci"][1]:+.0f}]' for t in TG[1:]))
say('\n######## linear probes on the final encoder layer of the recognisers')
for m,fn in(('Zipformer','probe_zip_1'),('PhoWhisper','probe_pho_12'),('Whisper-large-v3','probe_large_32')):
    q=np.load(f'{R}/results/mechanism/enc/{fn}.npz'); cn=np.array([str(x) for x in q['conds']]); w=Boot(q['row'][:,0].astype(int),cn[q['row'][:,1]]); assert set(G['pooled'])<={c.rsplit('_',1)[0] for c in cn}
    for reg in('nat','multi'):
        for g,cs in G.items():
            for p in E3:
                r={}
                for k,t in enumerate(TG): ok=q[reg][:,k]==q['y'][:,k]; r[t]=D(w.acc(ok,[f'{c}_{p}' for c in cs]),w.acc(ok,[c+'_noisy' for c in cs]))
                J[f'encoder|{m}|{reg}|{g}|{p}']=r; say(f'{m:16s} {reg:5s} {g:6s} {p:8s}',' | '.join(f'{t} {f(r[t])}' for t in TG))
say('\n######## WER, change against the noisy clips')
A={(r['asr'],r['scope'],r['proc'],r['measure']):r for r in json.load(open(R+'/results/paper/asr_stats.json'))}
for a in('zipformer','PhoWhisper int8','PhoWhisper fp16','Whisper-large-v3'):
    for g in G:
        for p in E3+('mix50','mix75'):
            r=A.get((a,g,p,'err'))
            if r: J[f'wer|{a}|{g}|{p}']=dict(diff=r['diff'],ci=[r['lo'],r['hi']]); say(f'{a:16s} {g:6s} {p:8s}',f(J[f'wer|{a}|{g}|{p}']))
say('\n######## WER: change in babble minus change in environmental sound')
import pandas as pd; q=pd.read_csv(R+'/results/paper/asr_clips.csv.gz'); I=np.sort(q.i.unique()); B=np.random.default_rng(0).integers(len(I),size=(5000,len(I)))
def wer(a,nz,p): g=q[(q.asr==a)&(q.noise==nz)&(q.proc==p)].groupby('i')[['err','n']].sum().reindex(I).fillna(0); x,n=g.err.values.astype(float),g.n.values.astype(float); return np.r_[100*x.sum()/n.sum(),100*x[B].sum(1)/n[B].sum(1)]
for a in('zipformer','PhoWhisper int8','PhoWhisper fp16','Whisper-large-v3'):
    for p in E3:
        if ((q.asr==a)&(q.proc==p)).any(): r=D(wer(a,'babble',p)-wer(a,'babble','noisy'),wer(a,'env',p)-wer(a,'env','noisy')); J[f'wer|{a}|babble minus env|{p}']=r; say(f'{a:16s} {p:8s}',f(r))
json.dump(J,open(O+'.json','w'),indent=0,sort_keys=True); say('\nExploratory; no correction for the number of comparisons.')
