# Test M6 of docs/protocol_mechanism.md (amendment 5): the 75% mix without its noise (spk25) and without its speech (noi25).
# usage: split_ana.py <repo root> <folder with the unpacked split_results.zip> [out folder] [folder with the unpacked large75_results.zip]
import sys,os,json,glob; RR,KF=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else RR+'/results/mechanism'; LF=sys.argv[4] if len(sys.argv)>4 else None; SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper
from concurrent.futures import ProcessPoolExecutor
def main():
    log=open(OUT+'/split_stats.txt','w',encoding='utf-8'); J={}
    def say(*a): print(*a); print(*a,file=log)
    REL=dict(zip='zipformer',pho='PhoWhisper fp16',large='Whisper-large-v3'); N={a:{} for a in REL.values()}; X75={}
    for k,a in REL.items(): [N[a].update(rd(f)) for f in glob.glob(f'{KF}/{k}_*.jsonl')]
    if LF: [X75.update(rd(f)) for f in glob.glob(LF+'/large_*.jsonl')]; Z75={}; [Z75.update(rd(f)) for f in glob.glob(LF+'/zip_*.jsonl')]
    J['check']={}
    for a,h in N.items():
        ref={**S[a],**({k:v for k,v in X75.items()} if a=='Whisper-large-v3' else {})}; ck=[k for k in h if k in ref]; J['check'][a]=dict(same=sum(cl(h[k])==cl(ref[k]) for k in ck),n=len(ck)); assert sum(k.endswith('_noi25') for k in h)==sum(k.endswith('_spk25') for k in h)==2000,a
    say('new transcripts',{a:len(h) for a,h in N.items()},'| known clips transcribed again, identical:',J['check'])
    old=pd.read_csv(RR+'/results/paper/asr_clips.csv.gz')[['asr','i','noise','snr','proc','n','err']]; Q=[]; T_=[(a,{k:v for k,v in h.items() if k.endswith(('_noi25','_spk25'))}) for a,h in N.items()]
    if LF: T_+=[('Whisper-large-v3',{k:v for k,v in X75.items() if k.endswith('_mix75')}),('zip again',{k:v for k,v in Z75.items() if k.endswith(('_dpdfnet2','_mix75'))}),('zip again',{k:v for k,v in N['zipformer'].items() if k.endswith(('_noi25','_spk25'))})]
    with ProcessPoolExecutor(4) as ex:
        for a,h in T_:
            for k,q,_ in ex.map(one,sorted(h.items()),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); Q.append((a,int(i),nz,int(sn),p,q[0],q[1]))
    d=pd.concat([old,pd.DataFrame(Q,columns=old.columns)]); B=np.random.default_rng(0).integers(500,size=(5000,500))
    def cell(a,p,c=None):
        x=d[(d.asr==a)&(d.proc==p)]; x=x if c is None else x[(x.noise==c[0])&(x.snr==c[1])]; g=x.groupby('i')[['err','n']].sum().reindex(range(500)); assert g.notna().all().all(),(a,p); return g.err.values.astype(float),g.n.values.astype(float)
    w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); dif=lambda x,y:dict(diff=w(x)-w(y),ci=[float(np.percentile(bs(x)-bs(y),q)) for q in(2.5,97.5)]); fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}]"
    for a in list(REL.values())+(['zip again'] if LF else []):
        C={p:cell(a,p) for p in('noisy','dpdfnet2','mix75','spk25','noi25') if ((d.asr==a)&(d.proc==p)).any()}; J[a]=dict(wer={p:w(t) for p,t in C.items()}); say('\n'+a,{p:round(float(w(t)),2) for p,t in C.items()})
        for x,y in(('noi25','dpdfnet2'),('spk25','dpdfnet2'),('mix75','spk25'),('mix75','noi25'),('noi25','noisy'),('spk25','noisy')):
            if x in C and y in C: J[a][f'{x} - {y}']=r=dif(C[x],C[y]); r['cond']={f'{n} {s}':dif(cell(a,x,(n,s)),cell(a,y,(n,s))) for n in('babble','env') for s in(0,5)}; say(f'   {x} minus {y}: {fm(r)} |',{k:fm(v) for k,v in r['cond'].items()})
        if 'mix75' in C:
            g=(bs(C['dpdfnet2'])-bs(C['mix75'])); q=(bs(C['dpdfnet2'])-bs(C['noi25']))/g; J[a]['share noise']=dict(v=(w(C['dpdfnet2'])-w(C['noi25']))/(w(C['dpdfnet2'])-w(C['mix75'])),ci=[float(np.percentile(q,z)) for z in(2.5,97.5)]); say(f"   share of the benefit of the mix reached by its noise alone: {J[a]['share noise']['v']:.0%} [{J[a]['share noise']['ci'][0]:.0%},{J[a]['share noise']['ci'][1]:.0%}]")
    lo={a:J[a]['noi25 - dpdfnet2']['ci'][1]<0 for a in REL.values()}; two=[lo['zipformer'],lo['PhoWhisper fp16']]; J['M6']=dict(below=lo,result='below zero in both' if all(two) else 'below zero in one' if any(two) else 'not below zero in either'); say('\nM6 (registered, Zipformer and PhoWhisper):',J['M6'])
    json.dump(J,open(OUT+'/split_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
