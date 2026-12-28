# Part T5b of docs/protocol_intervention.md (exploratory): do the enhanced onsets cost more words than the enhanced middle of the rhyme for every kind of consonant, and at equal local SNR?
# usage: onset_extra.py <repo root>      reads results/intervention/raw/region_{zip,pho}.jsonl.gz, regions_500.json, local_snr.csv.gz (from local_snr.py)   -> results/intervention/onset_extra.{json,txt}
# A reference word is lost by a signal if it is right in the transcript of the noisy clip and wrong in that of the signal, won back in the opposite case (word alignment of ana.py). Net loss = lost - won back, per 100 words.
# Intervals: 95%, 5,000 resamples of the 19 VIVOS speakers and the 150 FLEURS sentences, seed 0.
# Corrected on 28 December 2026: ali() returns the words from the last to the first, and until then the list was not turned round here, so that every word had the outcome of the word at the mirrored place. The assertion below compares every word.
# Added on the same day (exploratory, written after the results): (iii) the difference at equal local SNR. All stretches are sorted into ten bins of local SNR with the same number of stretches; the difference onsets minus middle stretches is taken inside each bin and averaged with the number of stretches in the bin as weight.
import sys,os,re,json,gzip; ROOT=sys.argv[1]; sys.argv=['x',ROOT]
exec(open(sys.path[0]+'/ana.py').read().split('rows=[]')[0])          # sp() and ali(); the names T, W, L, K are taken by that file
import seglab,tcommon
clean_=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip(); II=ROOT+'/results/intervention/'; OUT=[]; JJ={}
def say(*a): t=' '.join(str(x) for x in a); print(t); OUT.append(t)
LST=pd.read_csv(ROOT+'/results/list_500.csv'); viv=(LST.corpus=='vivos').values; SPK=np.where(viv,LST.spk.astype(str),['F%03d'%i for i in range(500)]); names_u=sorted(set(SPK[viv]))+sorted(set(SPK[~viv])); UN=pd.Series(np.arange(len(names_u)),index=names_u)[SPK].values; nv=len(set(SPK[viv])); gen=np.random.default_rng(0); DR=np.zeros((5000,len(names_u)),'float32'); DR[:,:nv]=gen.multinomial(nv,np.full(nv,1/nv),size=5000); mm=len(names_u)-nv; DR[:,nv:]=gen.multinomial(mm,np.full(mm,1/mm),size=5000)
def pool(i,x): return np.bincount(UN[i],np.asarray(x,float),len(names_u))                    # sum per unit
def est(fn,*S): v=float(fn(*[s.sum() for s in S])); b=fn(*[DR@s for s in S]); return dict(est=v,lo=float(np.percentile(b,2.5)),hi=float(np.percentile(b,97.5)))
show=lambda r,k=1:f"{r['est']:+.{k}f} [{r['lo']:+.{k}f}, {r['hi']:+.{k}f}]"
RG=json.load(open(II+'regions_500.json')); REF={i:clean_(t).split() for i,t in enumerate(LST.txt)}; assert all([w for w,*_ in RG[str(i)]]==REF[i] for i in range(500))
CLS={'stops':'p b t đ c tr ch th'.split(),'fricatives':'ph v x s d gi r kh g h'.split(),'nasals':'m n nh ng'.split(),'lateral':['l'],'none':['']}; OF={o:c for c,v in CLS.items() for o in v}          # the classes of mech_extra.py, onsets written as seglab.seg() returns them
NC=[(a,b) for a in('env','babble') for b in(0,5)]; SN=pd.read_csv(II+'local_snr.csv.gz'); SG=('N','rEO','rEM','E')
W5=[(i,j) for i in range(500) for j,(w,a,r,e) in enumerate(RG[str(i)]) if a is not None]; wi=np.array([i for i,j in W5]); wj=np.array([j for i,j in W5]); onset=[];
for i,j in W5:
    b,t=sp(REF[i][j]); o=seglab.seg(b)[0] if tcommon.SYL.fullmatch(b) else None; onset.append(OF.get(o,'other') if o is not None else 'other')
onset=np.array(onset); zero=np.array([RG[str(i)][j][2]==RG[str(i)][j][1] for i,j in W5]); say('words with boundaries',len(W5),'| by class of the onset',{c:int((onset==c).sum()) for c in list(CLS)+['other']},'| aligned onset of zero length',int(zero.sum()),'of which written without onset',int((zero&(onset=='none')).sum()))
JJ['words']=dict(n=len(W5),by_class={c:int((onset==c).sum()) for c in list(CLS)+['other']},zero_length=int(zero.sum()))
SNR={}                                                              # (noise, snr) -> arrays over W5 of the local SNR of the onset and of the middle stretch (nan if the word has no stretch)
for (nz,sn),d in SN.groupby(['noise','snr']): q=d.set_index(['i','word']); ix=pd.MultiIndex.from_arrays([wi,wj]); SNR[nz,sn]=(q.snr_onset.reindex(ix).values,q.snr_middle.reindex(ix).values)
allv=np.concatenate([v for c in NC for v in SNR[c]]); allv=allv[~np.isnan(allv)]; cut=np.percentile(allv,[100/3,200/3]); JJ['tercile limits in dB']=[float(x) for x in cut]; say('local SNR of the exchanged stretches: limits of the terciles %.1f and %.1f dB | mean of the onsets %.1f, of the middle stretches %.1f dB'%(cut[0],cut[1],np.nanmean(np.concatenate([SNR[c][0] for c in NC])),np.nanmean(np.concatenate([SNR[c][1] for c in NC]))))
JJ['local SNR in dB']=dict(onset=float(np.nanmean(np.concatenate([SNR[c][0] for c in NC]))),middle=float(np.nanmean(np.concatenate([SNR[c][1] for c in NC]))))
for a,an in(('zip','Zipformer'),('pho','PhoWhisper')):
    H={}
    for l in gzip.open(f'{II}raw/region_{a}.jsonl.gz','rt',encoding='utf-8'):
        r=json.loads(l); i,c=r['k'].split('|'); nz,sn,s=c.split('_',2)
        if s in SG and nz!='none': H[int(i),nz,int(sn),s]=r['hyp']
    RT={}
    for (i,nz,sn,s),h in H.items(): o,ins=ali(' '.join(REF[i]),clean_(h)); o=o[::-1]; assert [''.join(x[0]) for x,y in o]==[''.join(sp(w_)[0]) for w_ in REF[i]]; RT[i,nz,sn,s]=np.array([y is not None and x==y for x,y in o])
    right=lambda c,s:np.array([RT[i,c[0],c[1],s][j] for i,j in W5]).astype(int); say(f'\n=== {an}')
    R={s:{c:right(c,s) for c in NC} for s in SG}; loss={s:{c:R['N'][c]-R[s][c] for c in NC} for s in SG[1:]}; one=np.ones(len(W5))
    def net(s,mask): return sum(pool(wi,loss[s][c]*mask[c]) for c in NC),sum(pool(wi,one*mask[c]) for c in NC)                     # mask: dict condition -> 0/1 per word
    ratio=lambda x,y:100*x/y; diff=lambda x1,y1,x2,y2:100*(x1/y1-x2/y2)
    al={c:one for c in NC}; say('  all words with boundaries: net loss per 100 words,',', '.join(f"{s} {show(est(ratio,*net(s,al)))}" for s in SG[1:]))
    for s in SG[1:]: JJ[f'{a}|all|{s}']=est(ratio,*net(s,al))
    JJ[f'{a}|all|rEO - rEM']=est(diff,*net('rEO',al),*net('rEM',al))
    say('  (i) by class of the onset:')
    for k in list(CLS):
        mk={c:(onset==k).astype(float) for c in NC}; o_,m_=net('rEO',mk),net('rEM',mk); JJ[f'{a}|class|{k}|rEO']=x=est(ratio,*o_); JJ[f'{a}|class|{k}|rEM']=y=est(ratio,*m_); JJ[f'{a}|class|{k}|rEO - rEM']=d=est(diff,*o_,*m_); JJ[f'{a}|class|{k}|E']=e=est(ratio,*net('E',mk)); JJ[f'{a}|class|{k}|words']=int((onset==k).sum())*4
        say(f"      {k:11s} {int((onset==k).sum()):5d} words | onsets enhanced {show(x)} | middle of the rhyme enhanced {show(y)} | difference {show(d)} | whole clip enhanced {show(e)}")
    say('  (ii) by local SNR of the exchanged stretch (terciles over both kinds of stretch):')
    for t,(lo,hi) in enumerate(((-np.inf,cut[0]),(cut[0],cut[1]),(cut[1],np.inf))):
        mo={c:((SNR[c][0]>lo)&(SNR[c][0]<=hi)).astype(float) for c in NC}; mi={c:((SNR[c][1]>lo)&(SNR[c][1]<=hi)).astype(float) for c in NC}; o_,m_=net('rEO',mo),net('rEM',mi); JJ[f'{a}|snr tercile {t+1}|rEO']=x=est(ratio,*o_); JJ[f'{a}|snr tercile {t+1}|rEM']=y=est(ratio,*m_); JJ[f'{a}|snr tercile {t+1}|rEO - rEM']=d=est(diff,*o_,*m_)
        no,nm_=int(sum(v.sum() for v in mo.values())),int(sum(v.sum() for v in mi.values())); JJ[f'{a}|snr tercile {t+1}|stretches']=dict(onset=no,middle=nm_); mso=float(np.concatenate([SNR[c][0][mo[c]>0] for c in NC]).mean()); msm=float(np.concatenate([SNR[c][1][mi[c]>0] for c in NC]).mean()); JJ[f'{a}|snr tercile {t+1}|mean SNR']=dict(onset=mso,middle=msm)
        say(f"      tercile {t+1}: onsets {no:6d} (mean {mso:+.1f} dB) {show(x)} | middle stretches {nm_:6d} (mean {msm:+.1f} dB) {show(y)} | difference {show(d)}")
    def atequal(edges,conds):                                              # conds: the groups of noise conditions inside which the bins are formed
        S1=[];S2=[];wt=[]
        for g in conds:
            v=np.concatenate([x for c in g for x in SNR[c]]); v=v[~np.isnan(v)]; ed=np.percentile(v,np.linspace(0,100,edges+1)); ed[0],ed[-1]=-np.inf,np.inf
            for lo,hi in zip(ed[:-1],ed[1:]):
                q=[net(s_,{c:(((SNR[c][z]>lo)&(SNR[c][z]<=hi)).astype(float) if c in g else 0*one) for c in NC}) for z,s_ in((0,'rEO'),(1,'rEM'))]; S1+=[q[0][0],q[1][0]]; S2+=[q[0][1],q[1][1]]; wt.append(q[0][1].sum()+q[1][1].sum())
        wt=np.array(wt)/sum(wt); fn=lambda *z:100*sum(w_*(z[4*k]/z[4*k+1]-z[4*k+2]/z[4*k+3]) for k,w_ in enumerate(wt)); return est(fn,*[x for k in range(len(wt)) for x in(S1[2*k],S2[2*k],S1[2*k+1],S2[2*k+1])])
    JJ[f'{a}|equal local SNR|rEO - rEM']=x=atequal(10,[NC]); JJ[f'{a}|equal local SNR inside each noise condition|rEO - rEM']=y=atequal(5,[[c] for c in NC]); d_=JJ[f'{a}|all|rEO - rEM']; JJ[f'{a}|equal local SNR|share of the difference that remains in %']=100*x['est']/d_['est']
    say(f"  (iii) at equal local SNR (ten bins): difference {show(x,2)}, of {show(d_,2)} for all words = {100*x['est']/d_['est']:.0f}% | with five bins inside each of the four noise conditions {show(y,2)}")
    JJ[f'{a}|reading: the difference stays above zero in every tercile']=bool(all(JJ[f'{a}|snr tercile {t}|rEO - rEM']['lo']>0 for t in(1,2,3)))
JJ['reading: the lower SNR of the onsets does not explain A2']=bool(all(JJ[f'{a}|reading: the difference stays above zero in every tercile'] for a in('zip','pho'))); JJ['reading: the difference vanishes in some tercile']={a:[t for t in(1,2,3) if JJ[f'{a}|snr tercile {t}|rEO - rEM']['lo']<=0] for a in('zip','pho')}
say('\nreading fixed in the plan: the difference stays above zero in every tercile for both recognisers:',JJ['reading: the lower SNR of the onsets does not explain A2'],'| terciles in which its interval reaches zero:',JJ['reading: the difference vanishes in some tercile'])
json.dump(JJ,open(II+'onset_extra.json','w'),indent=0,ensure_ascii=False); open(II+'onset_extra.txt','w',encoding='utf-8').write('\n'.join(OUT)+'\n')
