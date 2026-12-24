# Amendment 4 of docs/protocol_mechanism.md: the 25% and 75% mixes with Whisper-large-v3, and the Zipformer once more on another processor.
# usage: large75_ana.py <repo root> <folder with the unpacked large75_results.zip> [out folder] [folder with the unpacked joint_results.zip]
import sys,os,json,glob; RR,KF=sys.argv[1:3]; OUT=sys.argv[3] if len(sys.argv)>3 else RR+'/results/mechanism'; JF=sys.argv[4] if len(sys.argv)>4 else None; SD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,SD); sys.argv=['x',RR]
exec(open(SD+'/paper_asr.py',encoding='utf-8').read().split("if __name__=='__main__':")[0])          # one(): errors of one transcript, same alignment as in the paper
from concurrent.futures import ProcessPoolExecutor
def main():
    log=open(OUT+'/large75_stats.txt','w',encoding='utf-8'); J={}
    def say(*a): print(*a); print(*a,file=log)
    L,Z,G={},{},{}; [L.update(rd(f)) for f in glob.glob(KF+'/large_*.jsonl')]; [Z.update(rd(f)) for f in glob.glob(KF+'/zip_*.jsonl')]
    if JF: [G.update(rd(f)) for f in glob.glob(JF+'/zip_j*.jsonl')]
    ck=[k for k in L if k.endswith('_dpdfnet2')]; zk=[k for k in Z if k in S['zipformer']]; J['check']=dict(large_same=sum(cl(L[k])==cl(S['Whisper-large-v3'][k]) for k in ck),large_n=len(ck),zip_same=sum(cl(Z[k])==cl(S['zipformer'][k]) for k in zk),zip_n=len(zk)); say('transcripts',len(L),'Whisper-large-v3,',len(Z),'Zipformer | identical to the stored ones:',J['check'])
    old=pd.read_csv(RR+'/results/paper/asr_clips.csv.gz')[['asr','i','noise','snr','proc','n','err']]; Q=[]
    with ProcessPoolExecutor(4) as ex:
        for a,h in (('large',{k:v for k,v in L.items() if not k.endswith('_dpdfnet2')}),('zip again',Z),('zip again',G)):
            for k,q,_ in ex.map(one,sorted(h.items()),chunksize=100): i,c=k.split('|'); nz,sn,p=c.split('_'); Q.append(('Whisper-large-v3' if a=='large' else a,int(i),nz,int(sn),p,q[0],q[1]))
    d=pd.concat([old,pd.DataFrame(Q,columns=old.columns)]); B=np.random.default_rng(0).integers(500,size=(5000,500))
    def cell(a,p,c=None):
        x=d[(d.asr==a)&(d.proc==p)]; x=x if c is None else x[(x.noise==c[0])&(x.snr==c[1])]; g=x.groupby('i')[['err','n']].sum().reindex(range(500)); assert g.notna().all().all(),(a,p); return g.err.values.astype(float),g.n.values.astype(float)
    w=lambda t:100*t[0].sum()/t[1].sum(); bs=lambda t:100*t[0][B].sum(1)/t[1][B].sum(1); dif=lambda x,y:dict(diff=w(x)-w(y),ci=[float(np.percentile(bs(x)-bs(y),q)) for q in(2.5,97.5)]); fm=lambda r:f"{r['diff']:+.2f} [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}]"
    a='Whisper-large-v3'; C={p:cell(a,p) for p in('noisy','mix25','mix50','mix75','dpdfnet2')}; J[a]=dict(wer={p:w(t) for p,t in C.items()}); say('\n'+a,{p:round(w(t),2) for p,t in C.items()})
    for x,y in(('mix25','noisy'),('mix50','noisy'),('mix75','noisy'),('dpdfnet2','noisy'),('mix75','dpdfnet2'),('mix75','mix50')): J[a][f'{x} - {y}']=r=dif(C[x],C[y]); r['cond']={f'{n} {s}':dif(cell(a,x,(n,s)),cell(a,y,(n,s))) for n in('babble','env') for s in(0,5)}; say(f'   {x} minus {y}: {fm(r)} |',{k:fm(v) for k,v in r['cond'].items()})
    say('\nZipformer, stored transcripts against the new ones (other processor)'); P=('clean','noisy','dpdfnet2','mix25','mix50','mix75'); J['zipformer']={}
    for p in P: x,y=cell('zip again',p),cell('zipformer',p); J['zipformer'][p]=dict(new=w(x),stored=w(y),**dif(x,y)); say(f'   {p:9s} new {w(x):.2f} stored {w(y):.2f} | new minus stored {fm(dif(x,y))}')
    for x,y in(('dpdfnet2','noisy'),('mix25','noisy'),('mix50','noisy'),('mix75','noisy')): J['zipformer'][f'{x} - {y}']=dict(new=dif(cell('zip again',x),cell('zip again',y)),stored=dif(cell('zipformer',x),cell('zipformer',y))); say(f'   {x} minus {y}: new {fm(J["zipformer"][f"{x} - {y}"]["new"])} | stored {fm(J["zipformer"][f"{x} - {y}"]["stored"])}')
    for g in('jgate','jtone','jfull'):
        if ((d.asr=='zip again')&(d.proc==g)).any(): J['zipformer'][f'{g} - mix50']=dict(new=dif(cell('zip again',g),cell('zip again','mix50')),stored=dif(cell('zip again',g),cell('zipformer','mix50'))); say(f'   {g} minus the 50% mix: against the new transcripts {fm(J["zipformer"][f"{g} - mix50"]["new"])} | against the stored ones {fm(J["zipformer"][f"{g} - mix50"]["stored"])}')
    json.dump(J,open(OUT+'/large75_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float); log.close()
if __name__=='__main__': main()
