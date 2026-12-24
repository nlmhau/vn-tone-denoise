# Statistics of docs/protocol_replication.md: H1 to H3 on ViMD with added noise (all recordings and by region), and on recordings with natural noise.
# usage: rep_ana.py <repo root> [folder with the unpacked rep_results.zip and rep_asr.zip]   (default: results/replication)   -> rep_stats.json, rep_stats.txt in that folder
import sys,json,os,re; ROOT=sys.argv[1]; SRC=sys.argv[2] if len(sys.argv)>2 else ROOT+'/results/replication'; sys.argv=['x',ROOT]
exec(open(sys.path[0]+'/ana.py').read().split('rows=[]')[0])          # sp() and ali(); do not reuse the names T and W
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
LST=pd.read_csv(SRC+'/rep_list.csv',keep_default_na=False); REF={k:cl(t) for k,t in zip(LST.key,LST.text)}; POS={k:n for n,k in enumerate(LST.key)}; INFO=json.load(open(SRC+'/rep_info.json'))
rd=lambda f:{(r:=json.loads(l))['k']:r['hyp'] for l in open(f,encoding='utf-8')}
ASR={n:rd(f'{SRC}/{f}') for n,f in(('Zipformer','rep_zip.jsonl'),('PhoWhisper','rep_pho_fp16.jsonl'),('Whisper-large-v3','rep_whisper_large_v3.jsonl')) if os.path.exists(f'{SRC}/{f}')}
rows=[]
for a,hyps in ASR.items():
    assert len(hyps)==INFO['clips'],(a,len(hyps))
    for k,h in hyps.items():
        key,cond=k.split('|'); o,ins=ali(REF[key],cl(h)); nz,sn,p=cond.split('_'); e=sum(x!=y for x,y in o)+ins; rows.append((a,key,nz,int(sn),p,len(o),e,min(e,len(o))))
d=pd.DataFrame(rows,columns=['asr','key','noise','snr','proc','n','err','cap']); d['i']=d.key.map(POS); d['part']=d.key.str.split('_').str[0]
m=pd.read_csv(SRC+'/rep_tone_syllables.csv.gz'); k_=m.cond.str.split('_',expand=True); m['noise'],m['snr'],m['proc']=k_[0],k_[1].astype(int),k_[2]; m['i']=m.key.map(POS); m['part']=m.key.str.split('_').str[0]; m['one']=1.
cln=m[m.cond=='none_99_clean'].set_index(['key','j'])
def test(x,ids,num,den):
    # pooled value per processing and its difference to 'noisy', paired bootstrap over the recordings in ids (5,000 resamples, seed 0, 95% interval)
    n=len(ids); pos={i:j for j,i in enumerate(ids)}; B=np.random.default_rng(0).integers(n,size=(5000,n)); cells={}; out={}
    for p,v in x.groupby('proc'): j=v.i.map(pos).values; cells[p]=(np.bincount(j,v[num],n),np.bincount(j,v[den],n))
    val=lambda t:float(100*t[0].sum()/t[1].sum()); bs=lambda t:100*t[0][B].sum(1)/np.maximum(t[1][B].sum(1),1e-9)
    for p,t in cells.items():
        r=dict(value=val(t),n=int(t[1].sum()))
        if p!='noisy' and 'noisy' in cells: e=bs(t)-bs(cells['noisy']); r.update(diff=val(t)-val(cells['noisy']),lo=float(np.percentile(e,2.5)),hi=float(np.percentile(e,97.5)))
        out[p]=r
    return out
J={}; REG=['North','Central','South']; RL=LST[LST.part=='R']; SCOPE={'all':RL.index.values,**{g:RL.index.values[(RL.region==g).values] for g in REG}}
for sc,ids in SCOPE.items():
    if not len(ids): continue
    for a in ASR:
        x=d[(d.asr==a)&d.i.isin(ids)]
        for nm,y in [('pooled',x[x.noise!='none'])]+[(f'{nz} {sn}',w) for (nz,sn),w in x[x.noise!='none'].groupby(['noise','snr'])]:
            for meas in('err','cap'):
                for p,r in test(y,ids,meas,'n').items(): J[f'R|wer|{a}|{meas}|{sc}|{nm}|{p}']=r
        c0=x[x.noise=='none']; J[f'R|wer|{a}|err|{sc}|clean']=dict(value=float(100*c0.err.sum()/c0.n.sum()),n=int(c0.n.sum()))
    for v in 'CAB':
        x=m[m.i.isin(ids)].copy(); x['acc']=(x[v]==x.ref).astype(float); x['merged']=(x[v].replace(4,3)==x.ref.replace(4,3)).astype(float)
        x['agree']=(x[v].values==cln[v].reindex(pd.MultiIndex.from_arrays([x.key,x.j])).values).astype(float)
        for nm,y in [('pooled',x[x.noise!='none'])]+[(f'{nz} {sn}',w) for (nz,sn),w in x[x.noise!='none'].groupby(['noise','snr'])]:
            for meas in('acc','merged','agree'):
                for p,r in test(y,ids,meas,'one').items(): J[f'R|tone|{v}|{meas}|{sc}|{nm}|{p}']=r
        c0=x[x.noise=='none']
        for meas in('acc','merged'): J[f'R|tone|{v}|{meas}|{sc}|clean']=dict(value=float(100*c0[meas].mean()),n=len(c0))
        J[f'R|tone|{v}|recall|{sc}|clean']={t:float(100*(c0[v][c0.ref==n_]==n_).mean()) for n_,t in enumerate(['ngang','huyen','sac','hoi','nga','nang']) if (c0.ref==n_).any()}
for src in('NV','NF'):
    ids=LST.index.values[(LST.part==src).values]
    if not len(ids): continue
    for a in ASR:
        for meas in('err','cap'):
            for p,r in test(d[(d.asr==a)&d.i.isin(ids)],ids,meas,'n').items(): J[f'{src}|wer|{a}|{meas}|{p}']=r
    for v in 'CAB':
        x=m[m.i.isin(ids)].copy(); x['acc']=(x[v]==x.ref).astype(float); x['merged']=(x[v].replace(4,3)==x.ref.replace(4,3)).astype(float)
        for meas in('acc','merged'):
            for p,r in test(x,ids,meas,'one').items(): J[f'{src}|tone|{v}|{meas}|{p}']=r
# ---- verdicts by the registered rule
above=lambda r:r['lo']>0; below=lambda r:r['hi']<0; word=lambda q:'replicated' if all(q) else 'partly replicated' if any(q) else 'not replicated'; MAIN=[a for a in('Zipformer','PhoWhisper') if a in ASR]; V_={}
for sc in SCOPE:
    if f'R|tone|C|acc|{sc}|pooled|noisy' not in J: continue
    h1=[above(J[f'R|tone|C|acc|{sc}|pooled|{p}']) for p in('gtcrn','dpdfnet2')]; h2=[above(J[f'R|wer|{a}|err|{sc}|pooled|{p}']) for a in MAIN for p in('gtcrn','dpdfnet2')]; h3=[below(J[f'R|wer|{a}|err|{sc}|pooled|mix50']) for a in MAIN]
    V_[sc]={'R-H1':word(h1),'R-H2':word(h2),'R-H3':word(h3)}
J['verdict']=V_; J['recognisers']=list(ASR); J['complete']=len(MAIN)==2
J['list']=dict(threshold=INFO['threshold'],steps=INFO['threshold_steps'],chosen=INFO['chosen'],by_region=INFO['by_region'],no_syllables=len(INFO['no_syllables']),clips=INFO['clips'],
    regions={g:dict(recordings=int((RL.region==g).sum()),provinces=int(RL[RL.region==g].prov.nunique()),female=int(((RL.region==g)&(RL.g=='FEMALE')).sum())) for g in REG},
    snr={p:[float(v.snr.min()),float(v.snr.median()),float(v.snr.max())] for p,v in LST.groupby('part')},seconds={p:float(v.dur.sum()) for p,v in LST.groupby('part')},
    words={p:int(sum(len(REF[k].split()) for k in v.key)) for p,v in LST.groupby('part')},syllables={p:int(((m.part==p)&m.cond.isin(['none_99_clean','nat_99_noisy'])).sum()) for p in LST.part.unique()})
json.dump(J,open(SRC+'/rep_stats.json','w'),indent=0,ensure_ascii=False); out=open(SRC+'/rep_stats.txt','w',encoding='utf-8')
def say(*a): print(*a); print(*a,file=out)
f3=lambda r:f"{r['value']:5.1f}"+(f" ({r['diff']:+.1f} [{r['lo']:+.1f},{r['hi']:+.1f}])" if 'diff' in r else '')
say('recordings',J['list']['chosen'],'| threshold',INFO['threshold'],'dB, steps',INFO['threshold_steps'],'| recognisers',list(ASR),'' if J['complete'] else '| NOT COMPLETE: a registered recogniser is missing')
say('part R by region',J['list']['regions']); say('SNR estimate min/median/max',{p:[round(x,1) for x in v] for p,v in J['list']['snr'].items()},'| words',J['list']['words'],'| scored syllables',J['list']['syllables'],'| recordings without usable syllables',J['list']['no_syllables'])
for sc in SCOPE:
    if sc not in V_: continue
    say(f'\n===== ViMD with added noise, {sc}: value on each signal (difference to noisy [95% interval]), the four noise conditions pooled'); say('verdict',V_[sc])
    for a in ASR: say(f'WER % {a:17s} clean {J[f"R|wer|{a}|err|{sc}|clean"]["value"]:5.1f} |',' | '.join(f'{p} {f3(J[f"R|wer|{a}|err|{sc}|pooled|{p}"])}' for p in('noisy','gtcrn','dpdfnet2','mix50')))
    for v in 'CA':
        for meas in('acc','merged','agree'): say(f'tone {v} {meas:7s}'+(f' clean {J[f"R|tone|{v}|{meas}|{sc}|clean"]["value"]:5.1f} |' if meas!='agree' else '             |'),' | '.join(f'{p} {f3(J[f"R|tone|{v}|{meas}|{sc}|pooled|{p}"])}' for p in('noisy','gtcrn','dpdfnet2','mix50')))
for src,nm in(('NV','ViMD'),('NF','FLEURS-vi')):
    if f'{src}|tone|C|acc|noisy' not in J: continue
    say(f'\n===== natural noise, {nm}: value on each signal (difference to unprocessed [95% interval])')
    for a in ASR: say(f'WER % {a:17s}',' | '.join(f'{p} {f3(J[f"{src}|wer|{a}|err|{p}"])}' for p in('noisy','gtcrn','dpdfnet2','mix50')))
    for v in 'CA':
        for meas in('acc','merged'): say(f'tone {v} {meas:7s}',' | '.join(f'{p} {f3(J[f"{src}|tone|{v}|{meas}|{p}"])}' for p in('noisy','gtcrn','dpdfnet2','mix50')))
out.close()
