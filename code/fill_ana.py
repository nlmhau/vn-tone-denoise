# Test M5 of docs/protocol_mechanism.md (amendment 2): noise from another sentence added to the enhanced signal.
# usage: fill_ana.py <repo root> <folder with the unpacked fill_results.zip> [out folder]
import sys,os,json,glob; RR,KF=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else RR+'/results/mechanism'; SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper
from concurrent.futures import ProcessPoolExecutor
def main():
    log=open(OUT+'/fill_stats.txt','w',encoding='utf-8'); J={}
    def say(*a): print(*a); print(*a,file=log)
    NM=dict(zip='zipformer',pho='PhoWhisper fp16',large='Whisper-large-v3'); N={v:{} for v in NM.values()}
    for k,a in NM.items():
        for f in glob.glob(f'{KF}/{k}_*.jsonl'): N[a].update(rd(f))
    inf=[r for f in glob.glob(KF+'/info_*.json') for r in json.load(open(f))]; say('clips per recogniser',{a:len(h) for a,h in N.items()},'| correlation of the added noise with the original noise: largest absolute value',round(max(abs(r[4]) for r in inf),3),'mean',round(float(np.mean([r[4] for r in inf])),4),'| mixtures',len(inf)); J['noise']=dict(n=len(inf),max_abs_corr=max(abs(r[4]) for r in inf))
    old=pd.read_csv(RR+'/results/paper/asr_clips.csv.gz')[['asr','i','noise','snr','proc','n','err']]; Q=[]
    with ProcessPoolExecutor(4) as ex:
        for a,h in N.items():
            K_=[k for k in h if k.endswith('_dpdfnet2')]; same=sum(cl(h[k])==cl(S[a][k]) for k in K_); say(f'{a}: DPDFNet2 clips transcribed again, same transcript {same} of {len(K_)}'); J.setdefault('decoder',{})[a]=dict(same=same,n=len(K_))
            for k,q,_ in ex.map(one,sorted((k,v) for k,v in h.items() if not k.endswith('_dpdfnet2')),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); Q.append((a,int(i),nz,int(sn),p,q[0],q[1]))
    d=pd.concat([old,pd.DataFrame(Q,columns=old.columns)]); B=np.random.default_rng(0).integers(500,size=(5000,500))
    def cell(a,p,c=None):
        x=d[(d.asr==a)&(d.proc==p)]; x=x if c is None else x[(x.noise==c[0])&(x.snr==c[1])]; g=x.groupby('i')[['err','n']].sum().reindex(range(500)); assert g.notna().all().all(),(a,p); return g.err.values.astype(float),g.n.values.astype(float)
    w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); ci=lambda v:[float(np.percentile(v,2.5)),float(np.percentile(v,97.5))]; dif=lambda x,y:dict(diff=w(x)-w(y),ci=ci(bs(x)-bs(y))); fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}]"
    say('\nWER, 4 noise conditions pooled'); has=lambda a,p:((d.asr==a)&(d.proc==p)).any(); call={}
    for a in NM.values():
        C={p:cell(a,p) for p in('clean','noisy','dpdfnet2','fill25','fill50','cfill25','mix75','mix50') if has(a,p)}; J[a]=dict(wer={p:w(t) for p,t in C.items()}); say(f'{a:17s}',' | '.join(f'{p} {w(t):.2f}' for p,t in C.items()))
        for x,y in(('fill25','dpdfnet2'),('fill50','dpdfnet2'),('fill25','noisy'),('fill50','noisy'),('fill25','mix75'),('fill50','mix50'),('mix75','dpdfnet2'),('mix50','dpdfnet2'),('cfill25','clean')):
            if x in C and y in C: J[a][f'{x} - {y}']=dif(C[x],C[y]); say(f'   {x} minus {y}: {fm(J[a][f"{x} - {y}"])}')
        for f,m in(('fill25','mix75'),('fill50','mix50')):
            if m in C: e=C['dpdfnet2']; v=100*(w(e)-w(C[f]))/(w(e)-w(C[m])); b=100*(bs(e)-bs(C[f]))/(bs(e)-bs(C[m])); J[a][f'share {f}']=dict(v=v,ci=ci(b)); say(f'   share of the benefit of {m} reached by {f}: {v:.0f}% [{ci(b)[0]:.0f},{ci(b)[1]:.0f}]')
        for c in(('babble',0),('babble',5),('env',0),('env',5)): J[a][f'{c[0]} {c[1]}']=r=dif(cell(a,'fill25',c),cell(a,'dpdfnet2',c)); say(f'      {c[0]} {c[1]} dB: fill25 minus dpdfnet2 {fm(r)}')
        call[a]=J[a]['fill25 - dpdfnet2']['ci'][1]<0
    r=[call['zipformer'],call['PhoWhisper fp16']]; J['M5']=dict(calls=call,result='both below zero' if all(r) else 'none below zero' if not any(r) else 'one of the two'); say('\nM5 (registered, Zipformer and PhoWhisper):',J['M5']['result'],call)
    z=[np.load(f) for f in sorted(glob.glob(KF+'/tone_*.npz'))]; t=pd.DataFrame(dict(i=np.concatenate([x['i'] for x in z]),cond=np.concatenate([x['cond'] for x in z]),ref=np.concatenate([x['ref'] for x in z]))); P=np.concatenate([x['pred'] for x in z]); t['proc']=t.cond.str.split('_').str[2]; m=np.load(RR+'/results/mechanism/mech_pred.npz'); cn=np.array([str(x) for x in m['conds']])[m['row'][:,1]]; nm=[str(x) for x in m['names']]; mp=np.array([x.split('_')[2] for x in cn]); nz=np.array([x.split('_')[0] for x in cn])!='none'; say('\ntone accuracy of the frozen classifiers, boundaries from clean speech')
    for k,v in enumerate('ABC'):
        ok=P[:,k]==t.ref.values; o=m['pred_clean'][:,nm.index(f'tone_{v}_frozen')]==m['row'][:,3]; ce=lambda ok,i,s:(np.bincount(i[s],ok[s].astype(float),500),np.bincount(i[s],None,500).astype(float)); C={p:ce(ok,t.i.values,(t.proc==p).values) for p in('fill25','fill50','cfill25')}; C.update({p:ce(o,m['row'][:,0].astype(int),(mp==p)&nz) for p in('noisy','mix50','mix75','dpdfnet2')}); C['clean']=ce(o,m['row'][:,0].astype(int),mp=='clean')
        bt=lambda t_:100*t_[0][B].sum(1)/t_[1][B].sum(1); J['tone_'+v]=dict(acc={p:w(x) for p,x in C.items()},**{f'{x} - {y}':dict(diff=w(C[x])-w(C[y]),ci=ci(bt(C[x])-bt(C[y]))) for x,y in(('fill25','noisy'),('fill25','dpdfnet2'),('fill25','mix75'),('fill50','noisy'),('fill50','mix50'))}); say(v,{p:round(w(x),1) for p,x in C.items()},'| fill25 minus noisy',fm(J['tone_'+v]['fill25 - noisy']),'| fill25 minus dpdfnet2',fm(J['tone_'+v]['fill25 - dpdfnet2']))
    json.dump(J,open(OUT+'/fill_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
