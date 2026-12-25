# Statistics of docs/protocol_intervention.md, parts A to H, V, S and T (T1, T2), and H1 to H3 of protocol_500.md with the same bootstrap.
# usage: iv_ana.py <repo root> [--incomplete]     reads results/intervention/ (counts_*.csv.gz from iv_counts.py, pitch_counts.csv.gz from iv_pitch.py, tone_source.npz, tone_cross.npz, tone_robust.npz, unseen_pred.npz, pairs_items.npz, sweep_tone_syllables.csv.gz, vico_*.csv.gz) and the stored main results
# writes iv_stats.json, iv_stats.txt there. Interval: 95% percentile bootstrap, 5,000 resamples, seed 0; unit: VIVOS speaker (19) or FLEURS sentence (150), drawn within each corpus. p: 20,000 resamples, two-sided. Holm over all registered tests; the three tests of part S and the four of part T, planned later, have their own corrections (the one over all tests up to that part is printed next to it).
import sys,os,json,numpy as np,pandas as pd; R=sys.argv[1]; INC='--incomplete' in sys.argv; I=R+'/results/intervention/'; have=lambda f:os.path.exists(I+f) or (not INC and sys.exit('missing: '+f))
LST=pd.read_csv(R+'/results/list_500.csv'); SPK=np.where(LST.corpus=='vivos',LST.spk,['F%03d'%i for i in range(500)]); STR=np.where(LST.corpus=='vivos',0,1); J={}; REG=[]; OUT=[]
def say(*a): t=' '.join(str(x) for x in a); print(t); OUT.append(t)
class Boot:
    """units and strata of the items -> matrices of how often every unit is drawn"""
    def __init__(s,unit,stratum):
        q=pd.DataFrame(dict(u=unit,s=stratum)).drop_duplicates('u').sort_values(['s','u']); s.names=list(q.u); s.of=pd.Series(np.arange(len(q)),index=q.u); s.st=q.s.values; s.M={}
    def draws(s,B):
        if B not in s.M:
            g=np.random.default_rng(0); M=np.zeros((B,len(s.st)),'float32')
            for v in np.unique(s.st): k=np.flatnonzero(s.st==v); M[:,k]=g.multinomial(len(k),np.full(len(k),1/len(k)),size=B)
            s.M[B]=M
        return s.M[B]
class Table:
    """num and den per item (sentence) and arm -> values and bootstrap of any function of the pooled values"""
    def __init__(s,d,num,den,item='key',arm='arm',units=None,strata=None,scale=100.):
        s.scale=scale; it=sorted(d[item].unique(),key=str); u=units if units is not None else {i:str(i) for i in it}; st=strata if strata is not None else {i:0 for i in it}; s.arms=list(dict.fromkeys(d[arm])); ai={a:k for k,a in enumerate(s.arms)}; s.b={}; s.X={}
        for nm,un in(('unit',u),('item',{i:str(i) for i in it})):
            b=Boot([un[i] for i in it],[st[i] for i in it]); r=b.of.reindex([un[i] for i in d[item]]).values; c=d[arm].map(ai).values; N,D=np.zeros((len(b.names),len(s.arms))),np.zeros((len(b.names),len(s.arms))); np.add.at(N,(r,c),d[num].values.astype(float)); np.add.at(D,(r,c),(d[den].values if isinstance(den,str) else np.full(len(d),float(den)))); s.b[nm]=b; s.X[nm]=(N,D)
    def val(s,nm='unit',B=None):
        N,D=s.X[nm]
        if B is None: n,m=N.sum(0),D.sum(0)
        else: W=s.b[nm].draws(B); n,m=W@N,W@D
        v=s.scale*n/np.maximum(m,1e-9); return {a:v[...,k] for k,a in enumerate(s.arms)}
    def stat(s,g,p=False):
        e=float(g(s.val())); r=dict(est=e)
        for nm,a in(('unit',''),('item','_item')): x=g(s.val(nm,5000)); r['lo'+a],r['hi'+a]=[float(q) for q in np.percentile(x,[2.5,97.5])]
        if p: x=g(s.val('unit',20000)); n=len(x); r['p']=float(min(1.,2*min((np.sum(x<=0)+1)/(n+1),(np.sum(x>=0)+1)/(n+1))))
        return r
f2=lambda r,k=2: f"{r['est']:+.{k}f} [{r['lo']:+.{k}f}, {r['hi']:+.{k}f}]"
def put(key,T,g,k=2,note=''): r=T.stat(g); J[key]=r; say(f'   {key:58s} {f2(r,k)}   (sentences: [{r["lo_item"]:+.{k}f}, {r["hi_item"]:+.{k}f}]) {note}'); return r
def test(name,key,T,g,sign,shift=0.):                              # a registered test: sign +1 or -1 is the predicted side of zero
    r=T.stat(lambda v:g(v)-shift,p=True); r.update(est=r['est']+shift,**{q:r[q]+shift for q in('lo','hi','lo_item','hi_item')}); r.update(test=name,sign=sign,shift=shift,side=bool(sign*(r['est']-shift)>0 and sign*((r['lo'] if sign>0 else r['hi'])-shift)>0)); J[key]=r; REG.append(key); say(f'   {key:58s} {f2(r)}   p {r["p"]:.4f}   (sentences: [{r["lo_item"]:+.2f}, {r["hi_item"]:+.2f}])')
unit5={str(i):SPK[i] for i in range(500)}; strat5={str(i):int(STR[i]) for i in range(500)}; NICE={'zip':'Zipformer','pho':'PhoWhisper','large':'Whisper-large-v3'}; MAIN=('zip','pho'); g_=lambda a,b:lambda v:v[a]-v[b]
def counts(s): d=pd.read_csv(f'{I}counts_{s}.csv.gz',dtype=dict(key=str)); d['arm']=d.arm.astype(str); return d
def t500(d,num='err',den='n',arm='arm'): return Table(d,num,den,arm=arm,units=unit5,strata=strat5)
def wers(T,tag):
    v=T.val()
    for a in T.arms: J[f'{tag}|wer|{a}']=float(v[a])
    say('   WER %:',', '.join(f'{a} {v[a]:.1f}' for a in T.arms))
def shapley3(v,p='rE',full='E'):
    f=lambda s:v['N'] if s=='' else v[full] if s=='ORP' else v[p+s]; S={}
    S['O']=(f('O')-f(''))/3+(f('OR')-f('R'))/6+(f('OP')-f('P'))/6+(f('ORP')-f('RP'))/3; S['R']=(f('R')-f(''))/3+(f('OR')-f('O'))/6+(f('RP')-f('P'))/6+(f('ORP')-f('OP'))/3; S['P']=(f('P')-f(''))/3+(f('OP')-f('O'))/6+(f('RP')-f('R'))/6+(f('ORP')-f('OR'))/3; return S
# ================= A
if have('counts_region.csv.gz'):
    d=counts('region'); say('\n=== A. Regions of the syllable'); G5=json.load(open(I+'regions_500.json')); q=[(r-a,e-r) for v in G5.values() for w,a,r,e in v if a is not None]; J['A|onset ms']=float(np.median([a for a,_ in q])); J['A|rhyme ms']=float(np.median([b for _,b in q])); J['A|words without boundaries']=sum(w[1] is None for v in G5.values() for w in v); J['A|onset share of the syllable']=float(100*sum(a for a,_ in q)/sum(a+b for a,b in q)); say('   median onset, rhyme (ms)',J['A|onset ms'],J['A|rhyme ms'],'| onset share of the syllable time %',round(J['A|onset share of the syllable'],1),'| words without boundaries',J['A|words without boundaries'])
    for a in('zip','pho','large'):
        x=d[d.asr==a]
        if not len(x): continue
        T=t500(x); say(' ',NICE[a]); wers(T,f'A|{a}'); tt=test if a in MAIN else (lambda n,k,T_,g,s:put(k,T_,g))
        tt('A1 '+NICE[a],f'A|{a}|A1 enhanced onsets - noisy',T,g_('rEO','N'),1); tt('A2 '+NICE[a],f'A|{a}|A2 enhanced onsets - enhanced M',T,g_('rEO','rEM'),1)
        put(f'A|{a}|rise: enhanced - noisy',T,g_('E','N')); put(f'A|{a}|enhanced M - noisy',T,g_('rEM','N')); put(f'A|{a}|enhanced rhymes - noisy',T,g_('rER','N')); put(f'A|{a}|enhanced rest - noisy',T,g_('rEP','N')); put(f'A|{a}|noisy M in enhanced - enhanced',T,g_('rNM','E'))
        for s,nm in(('O','onset'),('R','rhyme'),('P','rest')): put(f'A|{a}|share of the rise, {nm}',T,lambda v,s=s:shapley3(v)[s]); put(f'A|{a}|share of the rise in %, {nm}',T,lambda v,s=s:100*shapley3(v)[s]/(v['E']-v['N']),1)
        for s,nm in(('O','onsets'),('R','rhymes'),('M','M')): put(f'A|{a}|gap closed by clean {nm} in %',T,lambda v,s=s:100*(v['E']-v['cE'+s])/(v['E']-v['C']),1)
        if a in MAIN:
            for s,nm in(('O','onset'),('R','rhyme'),('P','rest')): put(f'A|{a}|GTCRN, share of the rise, {nm}',T,lambda v,s=s:shapley3(v,'rG','G')[s])
            put(f'A|{a}|GTCRN rise',T,g_('G','N')); put(f'A|{a}|GTCRN enhanced onsets - noisy',T,g_('rGO','N'))
            for nz,y in x[x.noise!='none'].groupby('noise'): Ty=t500(y); put(f'A|{a}|{nz}|A1',Ty,g_('rEO','N')); put(f'A|{a}|{nz}|A2',Ty,g_('rEO','rEM'))
# ================= B
if have('counts_source.csv.gz') and have('tone_source.npz'):
    say('\n=== B. Pitch, voice source, envelope'); z=np.load(I+'tone_source.npz'); row=z['row'].astype(int); ar=np.array([str(c).split('_',2)[2] for c in z['conds']])[row[:,1]]; Tt={}
    for n,v in enumerate('ABC'):
        T=t500(pd.DataFrame(dict(key=row[:,0].astype(str),arm=ar,ok=z['pred'][:,n]==row[:,3])),'ok',1.); Tt[v]=T; w=T.val(); J.update({f'B|tone {v}|{a}':float(w[a]) for a in T.arms}); say(f'   tone accuracy {v}:',', '.join(f'{a} {w[a]:.1f}' for a in T.arms))
        for a,b in(('pEC','pEE'),('pEF','pEE'),('pNC','pNN'),('wCE','wEE'),('wEC','wEE')): put(f'B|tone {v}|{a} - {b}',T,g_(a,b))
    J['B|check met']=bool(J['B|tone A|pEC - pEE']['lo']>0 and J['B|tone A|pEF - pEE']['hi']<0); say('   check of the manipulation (classifier A: clean contour better, flat contour worse than its own contour):',J['B|check met']); d=counts('source')
    for a in('zip','pho','large'):
        x=d[d.asr==a]
        if not len(x): continue
        T=t500(x); say(' ',NICE[a]); wers(T,f'B|{a}'); tt=test if a in MAIN else (lambda n,k,T_,g,s:put(k,T_,g))
        tt('B1 '+NICE[a],f'B|{a}|B1 flat - own pitch, enhanced',T,g_('pEF','pEE'),1); tt('B2 '+NICE[a],f'B|{a}|B2 enhanced - noisy, both with the clean pitch',T,g_('pEC','pNC'),1); tt('B3 '+NICE[a],f'B|{a}|B3 clean source - clean envelope',T,g_('wCE','wEC'),1)
        put(f'B|{a}|flat - own pitch, noisy',T,g_('pNF','pNN')); put(f'B|{a}|flat - own pitch, clean',T,g_('pCF','pCC')); put(f'B|{a}|enhanced - noisy, own pitch',T,g_('pEE','pNN')); put(f'B|{a}|rise that remains with the clean pitch in %',T,lambda v:100*(v['pEC']-v['pNC'])/(v['pEE']-v['pNN']),1)
        put(f'B|{a}|clean - own pitch, enhanced',T,g_('pEC','pEE')); put(f'B|{a}|clean - own pitch, noisy',T,g_('pNC','pNN')); put(f'B|{a}|resynthesis alone, enhanced (overlap-add)',T,g_('pEE','E')); put(f'B|{a}|resynthesis alone, noisy (overlap-add)',T,g_('pNN','N')); put(f'B|{a}|resynthesis alone, clean (overlap-add)',T,g_('pCC','C')); put(f'B|{a}|resynthesis alone, enhanced (vocoder)',T,g_('wEE','E')); put(f'B|{a}|resynthesis alone, clean (vocoder)',T,g_('wCC','C'))
        put(f'B|{a}|gap closed by the clean pitch in %',T,lambda v:100*(v['pEE']-v['pEC'])/(v['pEE']-v['pCC']),1); put(f'B|{a}|gap closed by clean onsets in %',T,lambda v:100*(v['pEE']-v['pEEo'])/(v['pEE']-v['pCC']),1); put(f'B|{a}|gap closed by clean pitch and onsets in %',T,lambda v:100*(v['pEE']-v['pECo'])/(v['pEE']-v['pCC']),1)
        put(f'B|{a}|gap closed by the clean source in %',T,lambda v:50*((v['wEE']-v['wCE'])+(v['wEC']-v['wCC']))/(v['wEE']-v['wCC']),1); put(f'B|{a}|gap closed by the clean envelope in %',T,lambda v:50*((v['wEE']-v['wEC'])+(v['wCE']-v['wCC']))/(v['wEE']-v['wCC']),1); put(f'B|{a}|clean source alone in %',T,lambda v:100*(v['wEE']-v['wCE'])/(v['wEE']-v['wCC']),1); put(f'B|{a}|clean envelope alone in %',T,lambda v:100*(v['wEE']-v['wEC'])/(v['wEE']-v['wCC']),1)
        if a in MAIN:
            put(f'B|{a}|GTCRN, enhanced - noisy, own pitch',T,g_('pGG','pNN')); put(f'B|{a}|GTCRN, enhanced - noisy, both with the clean pitch',T,g_('pGC','pNC')); put(f'B|{a}|GTCRN, rise that remains with the clean pitch in %',T,lambda v:100*(v['pGC']-v['pNC'])/(v['pGG']-v['pNN']),1); put(f'B|{a}|GTCRN, flat - own pitch',T,g_('pGF','pGG')); put(f'B|{a}|GTCRN, clean source - clean envelope',T,g_('wCG','wGC'))
            for nz,y in x[x.noise!='none'].groupby('noise'): Ty=t500(y); put(f'B|{a}|{nz}|enhanced - noisy, both with the clean pitch',Ty,g_('pEC','pNC')); put(f'B|{a}|{nz}|enhanced - noisy, own pitch',Ty,g_('pEE','pNN'))
# ================= A and B again with HarmoChrono (exploratory addition of 05:00 UTC)
if have('counts_hc.csv.gz'):
    d=counts('hc'); say('\n=== A and B with HarmoChrono as the enhanced signal (exploratory)')
    for a in MAIN:
        T=t500(d[d.asr==a]); say(' ',NICE[a]); wers(T,f'X|{a}'); put(f'X|{a}|enhanced - noisy',T,g_('E','N')); put(f'X|{a}|enhanced onsets - noisy',T,g_('rEO','N')); put(f'X|{a}|enhanced M - noisy',T,g_('rEM','N')); put(f'X|{a}|enhanced onsets - enhanced M',T,g_('rEO','rEM'))
        put(f'X|{a}|enhanced - noisy, own pitch',T,g_('pEE','pNN')); put(f'X|{a}|enhanced - noisy, both with the clean pitch',T,g_('pEC','pNC')); put(f'X|{a}|rise that remains with the clean pitch in %',T,lambda v:100*(v['pEC']-v['pNC'])/(v['pEE']-v['pNN']),1); put(f'X|{a}|clean source - clean envelope',T,g_('wCE','wEC'))
        put(f'X|{a}|clean source alone in %',T,lambda v:100*(v['wEE']-v['wCE'])/(v['wEE']-v['wCC']),1); put(f'X|{a}|clean envelope alone in %',T,lambda v:100*(v['wEE']-v['wEC'])/(v['wEE']-v['wCC']),1)
# ================= C
if have('pitch_counts.csv.gz'):
    say('\n=== C. Pitch of the enhanced signal against the clean recording'); d=pd.read_csv(I+'pitch_counts.csv.gz',dtype=dict(key=str)); d['arm']=d.proc; PR=[p for p in('noisy','gtcrn','dpdfnet2','hc','mix50') if p in set(d.proc)]; one=d[(d.proc=='noisy')&(d.tracker=='praat')]; J['C|frames used, % of the voiced frames of the clean recording']=float(100*one.ref.sum()/one.voiced.sum()); say('  frames used (voiced in the clean recording, both trackers agree): % of its voiced frames',round(J['C|frames used, % of the voiced frames of the clean recording'],1))
    for tr,no in(('crepe','C1'),('praat','C2')):
        x=d[d.tracker==tr]; T=t500(x,'hit50','ref'); v=T.val(); J.update({f'C|{tr}|within 50 cents|{p}':float(v[p]) for p in PR}); say(f'  {tr}: frames within 50 cents of the clean pitch %',{p:round(float(v[p]),1) for p in PR},'| reference frames',int(x[x.proc=='noisy'].ref.sum()))
        for p in PR[1:]: (test if p in('gtcrn','dpdfnet2') else lambda n,k,T_,g,s:put(k,T_,g))(f'{no} {p}',f'C|{tr}|{no} within 50 cents, {p} - noisy',T,g_(p,'noisy'),1)
        for num,den,nm in(('hit100','ref','within 100 cents'),('octave','ref','more than 6 semitones off'))+((('verr','frames','voicing decision wrong'),('gross','both','gross pitch error'),('hnr_abs','voiced','HNR error, dB')) if tr=='praat' else ())+(('contour_r','contours','contour correlation'),):
            T=Table(x,num,den,units=unit5,strata=strat5,scale=1. if nm.startswith(('HNR','contour')) else 100.); v=T.val(); J.update({f'C|{tr}|{nm}|{p}':float(v[p]) for p in PR}); say('  ',tr,nm,{p:round(float(v[p]),2) for p in PR}); [put(f'C|{tr}|{nm}, {p} - noisy',T,g_(p,'noisy')) for p in PR[1:3]]
        for nz,y in x.groupby('noise'): T=t500(y,'hit50','ref'); put(f'C|{tr}|{nz}|within 50 cents, dpdfnet2 - noisy',T,g_('dpdfnet2','noisy'))
# ================= D
if have('unseen_pred.npz'):
    say('\n=== D. Classifiers trained with noise that shares nothing with the test'); z=np.load(I+'unseen_pred.npz'); row=z['row'].astype(int); names=[str(n) for n in z['names']]; cp=np.array([str(c).split('_') for c in z['conds']]); pr=cp[row[:,1],2]; COL=dict(tone=3,onset=4,vowel=5,coda=6); P=[]
    pr=np.where(pr=='mix50hc','x',pr); keep=pr!='x'
    for n,nm in enumerate(names): q=nm.split('_'); P.append(pd.DataFrame(dict(key=row[keep,0].astype(str),arm=np.char.add(('_'.join(q[:-1]) if q[-1].isdigit() else nm)+'|',pr[keep].astype(str)),seed=np.char.add(nm+'|',pr[keep].astype(str)),ok=(z['pred'][keep,n]==row[keep,COL[q[0]]]).astype(float),one=1.)))
    P=pd.concat(P); T=t500(P.groupby(['key','arm'],as_index=False)[['ok','one']].sum(),'ok','one'); Ts=t500(P.groupby(['key','seed'],as_index=False)[['ok','one']].sum(),'ok','one',arm='seed'); v=T.val(); J.update({f'D|accuracy|{a}':float(v[a]) for a in T.arms})
    for m in dict.fromkeys(a.split('|')[0] for a in T.arms): say(f'   {m:26s}',{p:round(float(v[f"{m}|{p}"]),1) for p in('clean','noisy','gtcrn','dpdfnet2','hc','mix50') if f'{m}|{p}' in v})
    for p in('gtcrn','dpdfnet2'): test(f'D1 {p}',f'D|D1 tone C, unseen noise, {p} - noisy',T,g_(f'tone_C_nat_unseen|{p}',f'tone_C_nat_unseen|noisy'),1)
    rec=lambda m,p='dpdfnet2':lambda v:100*(v[f'{m}|{p}']-v[f'{m}|noisy'])/(v[f'{m}|clean']-v[f'{m}|noisy']); test('D2',f'D|D2 share recovered, tone - onset, unseen noise',T,lambda v:rec('tone_B_nat_unseen')(v)-rec('onset_B_nat_unseen')(v),1)
    for z_ in('seen','unseen'):
        for m in('tone','vowel','coda','onset'): put(f'D|share recovered in %, {m} B, {z_} noise',T,rec(f'{m}_B_nat_{z_}'),1)
        for m in('tone_C_nat','tone_A_nat','tone_B_nat','tone_C_multi'): [put(f'D|{m}, {z_} noise, {p} - noisy',T,g_(f'{m}_{z_}|{p}',f'{m}_{z_}|noisy')) for p in('gtcrn','dpdfnet2','hc')]
    for m in('tone_C_nat','tone_A_nat','tone_B_nat','tone_C_multi'): [put(f'D|{m}, {p}: gain with old noise - gain with unseen noise',T,lambda v,m=m,p=p:(v[f'{m}_seen|{p}']-v[f'{m}_seen|noisy'])-(v[f'{m}_unseen|{p}']-v[f'{m}_unseen|noisy'])) for p in('gtcrn','dpdfnet2')]
    for s in range(3): [put(f'D|seed {s}, tone C, unseen noise, {p} - noisy',Ts,g_(f'tone_C_nat_unseen_{s}|{p}',f'tone_C_nat_unseen_{s}|noisy')) for p in('gtcrn','dpdfnet2')]
    say('   exploratory (part T5a): the classifier trained with old noise minus its twin trained with unseen noise, signal by signal')
    for m in('tone_C_nat','tone_C_multi','tone_A_nat','tone_B_nat'): [put(f'D|{m}, {p}: old noise - unseen noise',T,g_(f'{m}_seen|{p}',f'{m}_unseen|{p}')) for p in('clean','noisy','gtcrn','dpdfnet2','hc')]
# ================= E
if have('pairs_items.npz'):
    say('\n=== E. Minimal pairs, PhoWhisper-small'); z=np.load(I+'pairs_items.npz'); it=z['items'].astype(int); S=z['ref'].astype('float64')-z['rival'].astype('float64'); sg=[str(s) for s in z['signals']]; P=[]          # items: sentence, word, kind (0 tone, 1 onset), number of rivals, index of the syllable for the tone classifier or -1
    for c,s in enumerate(sg): pc=s.split('_')[-1]; P.append(pd.DataFrame(dict(key=it[:,0].astype(str),kind=np.array(['tone','onset'])[it[:,2]],arm=pc,ok=(S[:,c]>0).astype(float),margin=S[:,c],one=1.)))
    P=pd.concat(P); P['arm']=P.kind+'|'+P.arm; T=t500(P,'ok','one'); v=T.val(); J.update({f'E|choice correct|{a}':float(v[a]) for a in T.arms}); J['E|items']={k:int(((it[:,2]==n)).sum()) for n,k in enumerate(('tone','onset'))}; say('   items',J['E|items'],'| rivals on average',{k:round(float(it[it[:,2]==n,3].mean()),1) for n,k in enumerate(('tone','onset'))})
    for k in('tone','onset'): say(f'   {k} choice correct %',{p:round(float(v[f"{k}|{p}"]),1) for p in('clean','noisy','gtcrn','dpdfnet2','mix50','silence')})
    ch=lambda k,p='dpdfnet2':lambda v:v[f'{k}|{p}']-v[f'{k}|noisy']; test('E1','E|E1 onset choice, dpdfnet2 - noisy',T,ch('onset'),-1); test('E2','E|E2 tone choice - onset choice, change by dpdfnet2',T,lambda v:ch('tone')(v)-ch('onset')(v),1)
    for p in('gtcrn','dpdfnet2','mix50'): [put(f'E|{k} choice, {p} - noisy',T,ch(k,p)) for k in('tone','onset')]
    hd=S[:,sg.index('silence')]<=0; Q=pd.concat([pd.DataFrame(dict(key=it[hd,0].astype(str),arm=np.array(['tone','onset'])[it[hd,2]]+np.array('|'+s.split('_')[-1],dtype=object),ok=(S[hd,c]>0).astype(float),one=1.)) for c,s in enumerate(sg) if s!='silence']); H=t500(Q,'ok','one'); v=H.val(); J.update({f'E|context alone fails|{a}':float(v[a]) for a in H.arms}); J['E|context alone fails|items']={k:int((hd&(it[:,2]==n)).sum()) for n,k in enumerate(('tone','onset'))}      # exploratory: only the items that the model gets wrong when it hears silence
    say('   exploratory, items that context alone gets wrong',J['E|context alone fails|items'],{a:round(float(v[a]),1) for a in H.arms}); [put(f'E|context alone fails|{k} choice, {p} - noisy',H,ch(k,p)) for p in('gtcrn','dpdfnet2','mix50') for k in('tone','onset')]; put('E|context alone fails|tone choice - onset choice, change by dpdfnet2',H,lambda v:ch('tone')(v)-ch('onset')(v))
    M=Table(P,'margin','one',units=unit5,strata=strat5,scale=1.); v=M.val(); J.update({f'E|margin|{a}':float(v[a]) for a in M.arms}); [put(f'E|margin in nats, {k}, {p} - noisy',M,ch(k,p)) for k in('tone','onset') for p in('gtcrn','dpdfnet2','mix50')]
# ================= F
if have('counts_sweep.csv.gz') and have('sweep_tone_syllables.csv.gz'):
    say('\n=== F. Weaker noise'); d=counts('sweep'); o=pd.read_csv(R+'/results/paper/asr_clips.csv.gz'); o['key']=o.i.astype(str); PR=('noisy','gtcrn','dpdfnet2','mix50')
    for a,nm in(('zip','zipformer'),('pho','PhoWhisper fp16')):
        if not (d.asr==a).any(): INC or sys.exit('missing: transcripts of the weaker noise by '+nm); say('  ',NICE[a],'not in yet'); continue
        x=pd.concat([d[d.asr==a][['key','noise','snr','arm','n','err']],o[(o.asr==nm)&(o.noise!='none')&o.proc.isin(PR)].rename(columns=dict(proc='arm'))[['key','noise','snr','arm','n','err']]]); x['arm']=x.snr.astype(int).astype(str)+'|'+x.arm; T=t500(x); v=T.val(); say(' ',NICE[a],{s:{p:round(float(v[f'{s}|{p}']),1) for p in PR} for s in(0,5,10,15,20)}); J.update({f'F|{a}|wer|{k}':float(q) for k,q in v.items()}); up=lambda s,p='dpdfnet2':lambda v:v[f'{s}|{p}']-v[f'{s}|noisy']
        test('F1 '+NICE[a],f'F|{a}|F1 rise at 0 dB - rise at 20 dB',T,lambda v:up(0)(v)-up(20)(v),1); [put(f'F|{a}|{s} dB, {p} - noisy',T,up(s,p)) for s in(0,5,10,15,20) for p in PR[1:]]
    m=pd.read_csv(I+'sweep_tone_syllables.csv.gz'); m=m.assign(key=m.key.astype(str),ok=(m.C==m.ref).astype(float),arm=m.cond.str.split('_').str[1]+'|'+m.cond.str.split('_').str[2])[['key','arm','ok']]; q=pd.read_csv(R+'/results/tone_v2/tone_v2_own_syllables.csv.gz'); c=q.cond.str.split('_',expand=True); q=q.assign(key=q.i.astype(str),ok=(q.C_clean==q.ref).astype(float),arm=c[1]+'|'+c[2])[c[0]!='none'][['key','arm','ok']]; m=pd.concat([m,q[q.arm.str.split('|').str[1].isin(PR)]]); T=t500(m,'ok',1.); v=T.val(); J.update({f'F|tone C|{k}':float(x) for k,x in v.items()}); say('  tone accuracy C',{s:{p:round(float(v[f'{s}|{p}']),1) for p in PR} for s in(0,5,10,15,20)}); [put(f'F|tone C|{s} dB, {p} - noisy',T,up(s,p)) for s in(0,5,10,15,20) for p in('gtcrn','dpdfnet2')]
    if os.path.exists(I+'sweep_snr.json'): q=json.load(open(I+'sweep_snr.json')); J['F|SNR estimate, median']={k:float(np.median([w[k] for w in q.values()])) for k in next(iter(q.values()))}; say('   median of the SNR estimate:',{k:round(x,1) for k,x in J['F|SNR estimate, median'].items()})
# ================= G
if have('counts_vimd75.csv.gz'):
    say('\n=== G. 75% mix on ViMD (300 recordings, one per speaker)'); d=counts('vimd75')
    for a in('zip','pho','large'):
        x=d[d.asr==a]
        if not len(x): continue
        ms='cap' if a=='large' else 'err'; T=Table(x,ms,'n'); v=T.val(); J.update({f'G|{a}|wer|{k}':float(q) for k,q in v.items()}); say(' ',NICE[a],{k:round(float(q),1) for k,q in v.items()},'(capped)' if a=='large' else ''); test('G1 '+NICE[a],f'G|{a}|G1 75% mix - noisy, margin +1.0',T,g_('mix75','noisy'),-1,shift=1.)
        if a=='large': put('G|large|75% mix - noisy, raw WER',Table(x,'err','n'),g_('mix75','noisy'))
# ================= V
if have('counts_vico.csv.gz') and have('vico_clips.csv.gz'):
    say('\n=== V. Natural recordings (ViCocktail test split)'); d=counts('vico'); q=pd.read_csv(I+'vico_clips.csv.gz',dtype=dict(key=str)); un=dict(zip(q.key,q.video)); st={k:0 for k in un}; low=set(q.sort_values('snr').key[:round(len(q)/3)]); J['V|clips']=len(q); J['V|videos']=int(q.video.nunique()); J['V|SNR estimate, median']=float(q.snr.median()); J['V|SNR estimate, lowest third below']=float(q[q.key.isin(low)].snr.max()); say('   clips',len(q),'videos',J['V|videos'],'| SNR estimate: median',round(J['V|SNR estimate, median'],1),'lowest third below',round(J['V|SNR estimate, lowest third below'],1))
    for a in('zip','pho','large'):
        x=d[d.asr==a]
        if not len(x): continue
        for sc,y in(('all',x),('lowest third',x[x.key.isin(low)])):
            T=Table(y,'cap' if a=='large' else 'err','n',units=un,strata=st); v=T.val(); J.update({f'V|{a}|{sc}|wer|{k}':float(w) for k,w in v.items()}); say(' ',NICE[a],sc,{k:round(float(w),1) for k,w in v.items()},'words',int(y[y.arm=='noisy'].n.sum()),'(capped)' if a=='large' else ''); tt=test if a in MAIN and sc=='all' else (lambda n,k,T_,g,s:put(k,T_,g)); tt('V1 '+NICE[a],f'V|{a}|{sc}|V1 dpdfnet2 - unprocessed',T,g_('dpdfnet2','noisy'),1); put(f'V|{a}|{sc}|gtcrn - unprocessed',T,g_('gtcrn','noisy')); put(f'V|{a}|{sc}|mix50 - unprocessed',T,g_('mix50','noisy'))
    if os.path.exists(I+'vico_tone.csv.gz'):
        m=pd.read_csv(I+'vico_tone.csv.gz',dtype=dict(key=str))
        for sc,y in(('all',m),('lowest third',m[m.key.isin(low)])): T=Table(y,'C','n',units=un,strata=st); v=T.val(); J.update({f'V|tone C|{sc}|{k}':float(w) for k,w in v.items()}); say('   tone accuracy C',sc,{k:round(float(w),1) for k,w in v.items()}); [put(f'V|tone C|{sc}|{p} - unprocessed',T,g_(p,'noisy')) for p in('gtcrn','dpdfnet2','mix50')]
# ================= H
if have('counts_level.csv.gz'):
    say('\n=== H. The same comparisons with every signal at the same level (RMS -26 dB)'); d=counts('level'); o=pd.read_csv(R+'/results/paper/asr_clips.csv.gz'); o['key']=o.i.astype(str); S5=json.load(open(R+'/results/mechanism/split_stats.json'))
    for a,nm in(('zip','zipformer'),('pho','PhoWhisper fp16')):
        T=t500(d[d.asr==a]); say(' ',NICE[a]); wers(T,f'H|{a}'); To=t500(o[(o.asr==nm)&(o.noise!='none')&o.proc.isin(['noisy','gtcrn','dpdfnet2','mix50','mix75'])].rename(columns=dict(proc='arm'))[['key','arm','n','err']])
        for p,q in(('gtcrn','noisy'),('dpdfnet2','noisy'),('mix50','noisy'),('mix75','noisy'),('mix75','dpdfnet2'),('spk25','dpdfnet2'),('noi25','dpdfnet2')):
            if p in To.arms: r=To.stat(g_(p,q)); J[f'H|{a}|original level|{p} - {q}']=r; nt='original level '+f2(r)
            else: r=S5[nm][f'{p} - {q}']; nt=f"original level {r['diff']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}] (over sentences)"
            r=put(f'H|{a}|equal level|{p} - {q}',T,g_(p,q),note=nt)
def holm(keys):
    o=sorted(keys,key=lambda k:J[k]['p']); m=len(o); a=0.
    for n,k in enumerate(o): a=max(a,min(1.,(m-n)*J[k]['p'])); J[k]['p_holm']=a; J[k]['met']=bool(J[k]['side'] and a<.05)
say(f'\n=== Registered tests of protocol_intervention.md: {len(REG)}, Holm correction at 5%'); holm(REG)
for k in REG: say(f"   {J[k]['test']:22s} {f2(J[k])}   p {J[k]['p']:.4f}   corrected {J[k]['p_holm']:.4f}   {'met' if J[k]['met'] else 'NOT met'}")
J['registered']=[dict(test=J[k]['test'],key=k,met=J[k]['met']) for k in REG]
# ================= S
if have('counts_cross.csv.gz') and have('tone_cross.npz'):
    R26,REG=REG,[]; say('\n=== S. Spectral envelope or voice source, and the two parts of the gain (planned at 08:44 UTC, after all results above)'); d=counts('cross'); z=np.load(I+'tone_cross.npz'); row=z['row'].astype(int); cn=np.array([str(c).split('_',2) for c in z['conds']]); q=pd.DataFrame(dict(key=row[:,0].astype(str),noise=cn[row[:,1],0],arm=cn[row[:,1],2])); J['S|sentences']=int(d.key.nunique()); assert d.key.nunique()==q.key.nunique()==500; GS={'E':('gEB','gEF','DPDFNet2'),'G':('gGB','gGF','GTCRN'),'H':('gHB','gHF','HarmoChrono')}; shr=lambda a,p,b='N':lambda v:100*(v[a]-v[b])/(v[p]-v[b])
    for n,c in enumerate('ABC'):
        T=t500(q.assign(ok=z['pred'][:,n]==row[:,3]),'ok',1.); w=T.val(); J.update({f'S|tone {c}|{a}':float(w[a]) for a in T.arms}); say(f'   tone accuracy {c}:',', '.join(f'{a} {w[a]:.1f}' for a in T.arms)); (test if c=='C' else lambda n_,k,T_,g,s:put(k,T_,g))('S2',f'S|tone {c}|S2 fine part alone - broad part alone',T,g_('gEF','gEB'),1)
        for p,(b,f,nm) in GS.items(): put(f'S|tone {c}|{nm} - noisy',T,g_(p,'N')); put(f'S|tone {c}|{nm}, fine part alone - noisy',T,g_(f,'N')); put(f'S|tone {c}|{nm}, broad part alone - noisy',T,g_(b,'N')); put(f'S|tone {c}|{nm}, fine part - broad part',T,g_(f,b)); put(f'S|tone {c}|{nm}, share of the gain by the fine part alone in %',T,shr(f,p),1); put(f'S|tone {c}|{nm}, share of the gain by the broad part alone in %',T,shr(b,p),1)
        put(f'S|tone {c}|both parts, phase of the noisy signal - DPDFNet2',T,g_('gEA','E'))
        if c=='C':
            for nz in('babble','env'): T=t500(q.assign(ok=z['pred'][:,n]==row[:,3])[q.noise==nz],'ok',1.); [put(f'S|tone C|{nz}|{t} - noisy',T,g_(a,'N')) for a,t in(('E','DPDFNet2'),('gEF','fine part alone'),('gEB','broad part alone'))]; put(f'S|tone C|{nz}|fine part - broad part',T,g_('gEF','gEB'))
    for a in('zip','pho','large'):
        x=d[d.asr==a]; T=t500(x); say(' ',NICE[a]); wers(T,f'S|{a}'); (test if a in MAIN else lambda n_,k,T_,g,s:put(k,T_,g))('S1 '+NICE[a],f'S|{a}|S1 enhanced - noisy envelope, both with the clean source',T,g_('xE','xN'),1)
        put(f'S|{a}|enhanced - noisy',T,g_('E','N')); put(f'S|{a}|share of the rise by the envelope alone in %',T,lambda v:100*(v['xE']-v['xN'])/(v['E']-v['N']),1); [put(f'S|{a}|clean source - own source, {s}',T,g_('x'+(s[1:] if s[0]=='g' else s),s)) for s in('N','E','gEB','gEF')]
        for s,t in(('gEB','broad part alone'),('gEF','fine part alone'),('gEA','both parts, phase of the noisy signal')): put(f'S|{a}|{t} - noisy',T,g_(s,'N'))
        put(f'S|{a}|both parts, phase of the noisy signal - DPDFNet2',T,g_('gEA','E')); put(f'S|{a}|fine part - broad part',T,g_('gEF','gEB')); put(f'S|{a}|clean source: broad part alone - noisy',T,g_('xEB','xN')); put(f'S|{a}|clean source: fine part alone - noisy',T,g_('xEF','xN')); put(f'S|{a}|enhanced - noisy, both with the clean pitch and voicing',T,g_('vE','vN')); put(f'S|{a}|vocoder with the clean source, clean speech',T,g_('xC','C'))
        for nz,y in x[x.noise!='none'].groupby('noise'): Ty=t500(y); put(f'S|{a}|{nz}|enhanced - noisy',Ty,g_('E','N')); put(f'S|{a}|{nz}|enhanced - noisy envelope, both with the clean source',Ty,g_('xE','xN')); put(f'S|{a}|{nz}|broad part alone - noisy',Ty,g_('gEB','N')); put(f'S|{a}|{nz}|fine part alone - noisy',Ty,g_('gEF','N')); put(f'S|{a}|{nz}|clean source - own source, N',Ty,g_('xN','N')); put(f'S|{a}|{nz}|clean source - own source, E',Ty,g_('xE','E'))
        if a in MAIN:
            for p in 'GH':
                b,f,nm=GS[p]; put(f'S|{a}|{nm} - noisy',T,g_(p,'N')); put(f'S|{a}|{nm} - noisy envelope, both with the clean source',T,g_('x'+p,'xN')); put(f'S|{a}|{nm}, share of the rise by the envelope alone in %',T,lambda v,p=p:100*(v['x'+p]-v['xN'])/(v[p]-v['N']),1); put(f'S|{a}|{nm}, broad part alone - noisy',T,g_(b,'N')); put(f'S|{a}|{nm}, fine part alone - noisy',T,g_(f,'N')); put(f'S|{a}|{nm}, clean source - own source',T,g_('x'+p,p))
                for nz,y in x[x.noise!='none'].groupby('noise'): put(f'S|{a}|{nz}|{nm} - noisy envelope, both with the clean source',t500(y),g_('x'+p,'xN'))
    al=R26+REG; own=list(REG); holm(al); a29={k:(J[k]['p_holm'],J[k]['met']) for k in al}; holm(R26); holm(own); say(f'\n   Registered tests of part S: {len(own)}, Holm correction at 5% (next to it the correction over all {len(al)} tests of this file)')
    for k in own: J[k]['p_holm_all'],J[k]['met_all']=a29[k]; say(f"   {J[k]['test']:22s} {f2(J[k])}   p {J[k]['p']:.4f}   corrected {J[k]['p_holm']:.4f}   {'met' if J[k]['met'] else 'NOT met'}   (over all {J[k]['p_holm_all']:.4f}, {'met' if J[k]['met_all'] else 'NOT met'})")
    J['S|earlier tests met in the correction over all']=sum(a29[k][1] for k in R26); say('   earlier tests met in the correction over all:',J['S|earlier tests met in the correction over all'],'of',len(R26)); J['registered S']=[dict(test=J[k]['test'],key=k,met=J[k]['met'],met_all=J[k]['met_all']) for k in own]
    sh=[J[f'S|{a}|share of the rise by the envelope alone in %'] for a in MAIN]; s1=[J[f'S|{a}|S1 enhanced - noisy envelope, both with the clean source']['met'] for a in MAIN]; J['S|reading: the enhanced envelope alone costs words']=all(s1); J['S|reading: this is most of the rise']=bool(all(s1) and all(r['lo']>50 for r in sh)); J['S|reading: the tone gain comes from the fine part']=bool(J['S|tone C|S2 fine part alone - broad part alone']['met'] and J['S|tone C|DPDFNet2, share of the gain by the fine part alone in %']['lo']>50); J['S|reading: the fine part alone costs words']={a:bool(J[f'S|{a}|fine part alone - noisy']['lo']>0) for a in MAIN}; [say('   '+k[2:],J[k]) for k in J if k.startswith('S|reading')]; REG=R26
# ================= T
if have('counts_robust.csv.gz') and have('tone_robust.npz'):
    S3,REG=[r['key'] for r in J['registered S']],[]; say('\n=== T. Answers to a second review: where the exchanged stretch lies (T1), slow and fast part of the pitch contour (T2); planned at 11:40 UTC'); d=counts('robust'); J['T|sentences']=int(d.key.nunique()); assert d.key.nunique()==500; MV=dict(rEOa=-20,rEOb=-10,rEOc=10,rEOd=20); RH=(('rES','first part'),('rEM','middle part'),('rEL','last part')); moved=lambda v:sum(v[m] for m in MV)/4-v['rEM']; shr2=lambda a,b,c:lambda v:100*(v[a]-v[c])/(v[b]-v[c])
    z=np.load(I+'tone_robust.npz'); row=z['row'].astype(int); cn=np.array([str(c).split('_',2) for c in z['conds']]); q=pd.DataFrame(dict(key=row[:,0].astype(str),arm=cn[row[:,1],2]))
    for n,c in enumerate('ABC'): T=t500(q.assign(ok=z['pred'][:,n]==row[:,3]),'ok',1.); w=T.val(); J.update({f'T|tone {c}|{a}':float(w[a]) for a in T.arms}); say(f'   tone accuracy {c}:',', '.join(f'{a} {w[a]:.1f}' for a in T.arms)); [put(f'T|tone {c}|{t}',T,g_(a,b)) for a,b,t in(('pES','pEC','slow part only - clean contour'),('pED','pES','fast part only - slow part only'),('pED','pEC','fast part only - clean contour'),('pEF','pEC','flat - clean contour'))]
    J['T|check of the manipulation']=bool(J['T|tone A|slow part only - clean contour']['hi']<0 and J['T|tone A|fast part only - slow part only']['lo']>0); say('   check of the manipulation (classifier A: less accurate without the fast part, more accurate with it):','passed' if J['T|check of the manipulation'] else 'NOT passed')
    for a in MAIN:
        x=d[d.asr==a]; T=t500(x); say(' ',NICE[a]); wers(T,f'T|{a}'); test('T1 '+NICE[a],f'T|{a}|T1 moved onset stretches - middle of the rhyme',T,moved,1)
        for m,ms in MV.items(): put(f'T|{a}|onset stretch moved by {ms:+d} ms - middle of the rhyme',T,g_(m,'rEM')); put(f'T|{a}|onset stretch moved by {ms:+d} ms - onset stretch',T,g_(m,'rEO')); put(f'T|{a}|onset stretch moved by {ms:+d} ms - noisy',T,g_(m,'N'))
        put(f'T|{a}|enhanced - noisy',T,g_('E','N')); put(f'T|{a}|onset - noisy',T,g_('rEO','N'))
        for m,nm in RH: put(f'T|{a}|onset - {nm} of the rhyme',T,g_('rEO',m)); put(f'T|{a}|{nm} of the rhyme - noisy',T,g_(m,'N'))
        for nz,y in x[x.noise!='none'].groupby('noise'): Ty=t500(y); put(f'T|{a}|{nz}|moved onset stretches - middle of the rhyme',Ty,moved); [put(f'T|{a}|{nz}|onset - {nm} of the rhyme',Ty,g_('rEO',m)) for m,nm in RH]
        test('T2 '+NICE[a],f'T|{a}|T2 slow part only - clean contour',T,g_('pES','pEC'),1); put(f'T|{a}|flat - clean contour',T,g_('pEF','pEC')); put(f'T|{a}|fast part only - clean contour',T,g_('pED','pEC')); put(f'T|{a}|share of the cost of a flat contour without the fast part in %',T,shr2('pES','pEF','pEC'),1); put(f'T|{a}|share of the cost of a flat contour without the slow part in %',T,shr2('pED','pEF','pEC'),1)
        put(f'T|{a}|clean recording: slow part only - own contour',T,g_('pCS','pCC')); put(f'T|{a}|clean recording: flat - own contour',T,g_('pCF','pCC')); put(f'T|{a}|clean recording: fast part only - own contour',T,g_('pCD','pCC')); put(f'T|{a}|clean recording: share of the cost of a flat contour without the fast part in %',T,shr2('pCS','pCF','pCC'),1)
    al=R26+S3+REG; own=list(REG); assert (len(R26),len(S3),len(own))==(26,3,4) and len(set(al))==len(al)==33; holm(al); a33={k:(J[k]['p_holm'],J[k]['met']) for k in al}; holm(R26); holm(S3); holm(own); say(f'\n   Registered tests of part T: {len(own)}, Holm correction at 5% (next to it the correction over all {len(al)} tests of this file)')
    for k in own: J[k]['p_holm_all'],J[k]['met_all']=a33[k]; say(f"   {J[k]['test']:22s} {f2(J[k])}   p {J[k]['p']:.4f}   corrected {J[k]['p_holm']:.4f}   {'met' if J[k]['met'] else 'NOT met'}   (over all {J[k]['p_holm_all']:.4f}, {'met' if J[k]['met_all'] else 'NOT met'})")
    J['T|earlier tests met in the correction over all']=sum(a33[k][1] for k in R26+S3); say('   earlier tests met in the correction over all:',J['T|earlier tests met in the correction over all'],'of',len(R26+S3)); J['registered T']=[dict(test=J[k]['test'],key=k,met=J[k]['met'],met_all=J[k]['met_all']) for k in own]
    t1=[J[f'T|{a}|T1 moved onset stretches - middle of the rhyme']['met'] for a in MAIN]; J['T|reading: the onset result holds when the boundaries are moved by 20 ms']=bool(all(t1) and all(J[f'T|{a}|onset stretch moved by {ms:+d} ms - middle of the rhyme']['est']>0 for a in MAIN for ms in MV.values())); J['T|reading: the onset is the most costly stretch']=bool(all(J[f'T|{a}|onset - {nm} of the rhyme']['lo']>0 for a in MAIN for _,nm in RH)); J['T|reading: the first part of the rhyme costs as much as the onset']={a:bool(J[f'T|{a}|onset - first part of the rhyme']['lo']<=0) for a in MAIN}
    t2=[J[f'T|{a}|T2 slow part only - clean contour']['met'] for a in MAIN]; J['T|reading: the recognisers need the fast movement of the pitch']=bool(J['T|check of the manipulation'] and all(t2)); J['T|reading: most of the cost of a flat contour comes from the fast movement']=bool(J['T|check of the manipulation'] and all(t2) and all(J[f'T|{a}|share of the cost of a flat contour without the fast part in %']['lo']>50 for a in MAIN)); say('   readings fixed in the plan:',{k[11:]:v for k,v in J.items() if k.startswith('T|reading')})
# ================= T4 (exploratory)
if have('pairs_all.npz'):
    say('\n=== T4. Minimal pairs with equal chance (exploratory): the share of its rivals that the correct syllable beats; chance is 50% for both kinds'); z=np.load(I+'pairs_all.npz'); cd=z['cand'].astype(int); S=z['scores'].astype('float64'); tk=z['tokens'].astype(int); fq=z['freq'].astype(int); pc=np.array([str(s).split('_')[-1] for s in z['signals']]); KD=np.array(['tone','onset'])
    g=pd.DataFrame(cd,columns=['i','w','kind','cand']); g['r']=np.arange(len(g)); g['item']=g.groupby(['i','w','kind'],sort=False).ngroup(); own=g[g.cand<0].set_index('item').r; assert own.index.is_unique and len(own)==g.item.nunique(); g=g[g.cand>=0].copy(); g['o']=own.reindex(g.item).values; WIN=(S[g.o.values]>S[g.r.values]).astype(float); g['same_tokens']=tk[g.r.values]==tk[g.o.values]; g['as_frequent']=fq[g.r.values]>=fq[g.o.values]; g['x']=np.arange(len(g)); ch=lambda k,p='dpdfnet2':lambda v:v[f'{k}|{p}']-v[f'{k}|noisy']
    for nm,keep,both in(('a, all words',None,False),('b, words with rivals of both kinds',None,True),('c, as b, rivals with as many tokens',g.same_tokens,True),('d, as b, rivals at least as frequent',g.as_frequent,True)):
        q=g if keep is None else g[keep.values]
        if both: nk=q.groupby(['i','w']).kind.nunique(); q=q[(nk.reindex(pd.MultiIndex.from_frame(q[['i','w']])).values==2)]
        it=q.groupby('item',sort=False).agg(i=('i','first'),kind=('kind','first'),n=('x','size'),tok=('r',lambda r:tk[r.values].mean()),tok_own=('o',lambda o:tk[o.values[0]])); G=q.item.values; u_,inv=np.unique(G,return_inverse=True); sh=np.zeros((len(u_),WIN.shape[1])); np.add.at(sh,inv,WIN[q.x.values]); sh/=np.bincount(inv)[:,None]; it=it.reindex(u_)
        P=pd.concat([pd.DataFrame(dict(key=it.i.values.astype(str),arm=np.char.add(KD[it.kind.values]+'|',pc[c]),share=sh[:,c],one=1.)) for c in range(WIN.shape[1])]); T=t500(P,'share','one'); v=T.val(); J.update({f'T4|{nm}|two-way choice|{a}':float(v[a]) for a in T.arms})
        for n,k in enumerate(('tone','onset')): m=it.kind.values==n; J[f'T4|{nm}|{k}|words']=int(m.sum()); J[f'T4|{nm}|{k}|rivals per word']=float(it.n.values[m].mean()); J[f'T4|{nm}|{k}|tokens per rival']=float(it.tok.values[m].mean()); J[f'T4|{nm}|{k}|tokens of the correct syllable']=float(it.tok_own.values[m].mean())
        say(f'   ({nm})',{k:f"{J[f'T4|{nm}|{k}|words']} words, {J[f'T4|{nm}|{k}|rivals per word']:.1f} rivals each, {J[f'T4|{nm}|{k}|tokens per rival']:.2f} tokens per rival" for k in('tone','onset')}); [say(f'      {k} choice correct %',{p:round(float(v[f"{k}|{p}"]),2) for p in('clean','noisy','gtcrn','dpdfnet2','mix50','silence')}) for k in('tone','onset')]
        for p in('gtcrn','dpdfnet2','mix50'): [put(f'T4|{nm}|{k} choice, {p} - noisy',T,ch(k,p)) for k in('tone','onset')]; put(f'T4|{nm}|tone choice - onset choice, change by {p}',T,lambda v,p=p:ch('tone',p)(v)-ch('onset',p)(v))
    J['T4|reading: the onset choice suffers more than the tone choice in every fair comparison']=bool(all(J[f'T4|{nm}|tone choice - onset choice, change by dpdfnet2']['lo']>0 for nm in('b, words with rivals of both kinds','c, as b, rivals with as many tokens','d, as b, rivals at least as frequent'))); say('   reading fixed in the plan: the difference of the changes is above zero in (b), (c) and (d):',J['T4|reading: the onset choice suffers more than the tone choice in every fair comparison'])
# ================= H1 to H3 again, speakers as units
say('\n=== H1 to H3 of protocol_500.md with speakers as units (Holm over these eight)'); H=[]; REG,keep=[],REG; o=pd.read_csv(R+'/results/paper/asr_clips.csv.gz'); o=o[o.noise!='none'].assign(key=lambda x:x.i.astype(str),arm=lambda x:x.proc); q=pd.read_csv(R+'/results/tone_v2/tone_v2_own_syllables.csv.gz'); c=q.cond.str.split('_',expand=True); q=q.assign(key=q.i.astype(str),ok=(q.C_clean==q.ref).astype(float),arm=c[2])[c[0]!='none']; T=t500(q,'ok',1.)
for p in('gtcrn','dpdfnet2'): test(f'H1 {p}',f'H|H1 tone C, {p} - noisy',T,g_(p,'noisy'),1)
for a,nm in(('zipformer','Zipformer'),('PhoWhisper int8','PhoWhisper')):
    T=t500(o[o.asr==a]); [test(f'H2 {nm} {p}',f'H|H2 {nm}, {p} - noisy',T,g_(p,'noisy'),1) for p in('gtcrn','dpdfnet2')]; test(f'H3 {nm}',f'H|H3 {nm}, 50% mix - noisy',T,g_('mix50','noisy'),-1)
holm(REG); [say(f"   {J[k]['test']:22s} {f2(J[k])}   corrected {J[k]['p_holm']:.4f}   {'met' if J[k]['met'] else 'NOT met'}") for k in REG]
json.dump(J,open(I+'iv_stats.json','w'),indent=0,ensure_ascii=False); open(I+'iv_stats.txt','w',encoding='utf-8').write('\n'.join(OUT)+'\n')
