# Amendments 9 and 10 of docs/protocol_mechanism.md: J5, J6 and J7 with four times the training (4,000 updates instead of 1,000), and what the longer training does to each model.
# usage: long_ana.py <repo root> [--long folder] [--two folder] [--joint folder] [--out folder] [--incomplete]      each folder holds run0, run1, run2 (run r = seed r)
#   defaults: results/mechanism/long (4,000 updates, all arms), /two (1,000: dual, late, ftm), /joint (1,000: ftn, fte), results/mechanism   -> long_stats.json, long_stats.txt
# Without --incomplete nothing is analysed unless all three runs of ftn, fte, dual and late are there with both amounts of training. The rules are in streams.py and in the reading rules after amendment 9.
import sys,argparse
p_=argparse.ArgumentParser(); p_.add_argument('root'); [p_.add_argument('--'+n) for n in('long','two','joint','out')]; p_.add_argument('--incomplete',action='store_true'); O_=p_.parse_args(); sys.argv=['x',O_.root]
from streams import *; import streams as st_
Bl,Z0,Ab='below zero','includes zero','above zero'; STAY='the recommendation stays'
READ={(Bl,Bl):'better than the fixed mix at both amounts of training',(Bl,Z0):'better than the fixed mix with 1,000 updates, not found with 4,000 updates; no claim in the abstract',(Z0,Bl):'better than the fixed mix with 4,000 updates, not found with 1,000 updates; no claim in the abstract',
      (Bl,Ab):'better than the fixed mix with 1,000 updates and worse with 4,000 updates; no claim in the abstract',(Ab,Bl):'better than the fixed mix with 4,000 updates and worse with 1,000 updates; no claim in the abstract',
      (Z0,Z0):f'not better than the fixed mix at either amount: {STAY}, also after four times the training',(Z0,Ab):f'not better than the fixed mix, and worse with 4,000 updates: {STAY}',(Ab,Z0):f'not better than the fixed mix, and worse with 1,000 updates: {STAY}',(Ab,Ab):f'worse than the fixed mix at both amounts: {STAY}'}
def main():
    M=O_.root+'/results/mechanism'; LG,TW,JN,OUT=O_.long or M+'/long',O_.two or M+'/two',O_.joint or M+'/joint',O_.out or M; lines=[]
    def say(*a): print(*a); lines.append(' '.join(map(str,a)))
    dirs={(4000,g):LG for g in ARM}; dirs.update({(1000,g):TW if g in('dual','late','ftm') else JN for g in ARM}); D=Runs(dirs,say,[(u_,g) for u_ in(1000,4000) for g in('ftn','fte','dual','late')],O_.incomplete)
    J=dict(have={f'{u_} {g}':D.have.get((u_,g),[]) for u_ in(1000,4000) for g in ARM},skipped={f'{u_} {g} {r}':v for (u_,g,r),v in D.skip.items()},log={f'{r} {g}':{k:l[k] for k in('dev','streams','decoder') if k in l} for (u_,g,r),l in D.log.items() if u_==4000}); J['wer']=head(D,[1000,4000],say); J['machine']=machine([LG],say)
    # reading rule 8: the same seed must give the same start with both amounts of training
    C={}
    for (u_,g,r),a in D.log.items():
        b=D.log.get((1000,g,r))
        if u_==4000 and b and 'dev' in a and 'dev' in b: v={f'dev before, {s} {k}':(a['dev']['0'][s][k],b['dev']['0'][s][k]) for s in b['dev']['0'] for k in b['dev']['0'][s]}; v['first update']=(a['loss'][0][0],b['loss'][0][0]); C[f'{g} {r}']=dict(max_diff=max(abs(x-y) for x,y in v.values()),agree=all(abs(x-y)<5e-4 for x,y in v.values()),off={k:x for k,x in v.items() if abs(x[0]-x[1])>=5e-4})
    J['check']=C; say('\nstart check, same seed with 4,000 and 1,000 updates (every difference below 0.0005):',{k:(v['agree'],round(v['max_diff'],6)) for k,v in C.items()}); [say('   DIFFERENT START:',k,v['off']) for k,v in C.items() if not v['agree']]
    J['4000']=tests(D,4000,say); J['1000']=tests(D,1000,lambda *a:None)          # two_stats is the source for 1,000 updates
    say('\n===== what more training does: 4,000 minus 1,000 updates, each model on its own test input and on clean speech (registered, 95%)'); J['more']={}
    for g in ARM:
        for p in(OWN[g],'clean')+tuple(x for x in SIG[g] if x not in(OWN[g],'clean')):
            q=D.full([(1,4000,g,p),(-1,1000,g,p)])
            if q is None: continue
            q['registered']=p in(OWN[g],'clean') and g!='ftm'; J['more'].setdefault(g,{})[p]=q; say(f"  {g} on {p}{'' if q['registered'] else ' (not registered)'}:",fm(q),'| OVER-FITTING: the interval lies above zero' if q['interval']==Ab else '',f"| whole interval between -1 and +1: {max(map(abs,q['ci']))<1}" if p==OWN[g] else ''); q['registered'] and say('     ',det(q))
    # addition to amendment 9: does longer training on enhanced speech remove its harm (J3), and is the mix still the better input?
    say('\n===== J3 at both amounts of training: DPDFNet2 output minus noisy speech, same recogniser (95%)'); J['J3']={}
    for g in('fte','ftn'):
        reg='' if g=='fte' else ' (not registered)'; q={str(u_):D.full([(1,u_,g,'dpdfnet2'),(-1,u_,g,'noisy')]) for u_ in(1000,4000)}; q['change']=D.full([(1,4000,g,'dpdfnet2'),(-1,4000,g,'noisy'),(-1,1000,g,'dpdfnet2'),(1,1000,g,'noisy')])
        q['mix50 minus dpdfnet2']={str(u_):D.full([(1,u_,g,'mix50'),(-1,u_,g,'dpdfnet2')]) for u_ in(1000,4000)}; q['mix50 minus noisy']={str(u_):D.full([(1,u_,g,'mix50'),(-1,u_,g,'noisy')]) for u_ in(1000,4000)}; J['J3'][g]=q
        for u_ in('1000','4000'): say(f'{g}{reg}, {u_} updates, DPDFNet2 minus noisy:',fm(q[u_])); say('     ',det(q[u_])); say('      50% mix minus DPDFNet2:',fm(q['mix50 minus dpdfnet2'][u_])); say('      50% mix minus noisy (not registered):',fm(q['mix50 minus noisy'][u_]))
        say(f'{g}{reg}, change of DPDFNet2 minus noisy from 1,000 to 4,000 updates:',fm(q['change']))
    z=J['J3']['fte']['4000']; m_=J['J3']['fte']['mix50 minus dpdfnet2']['4000']; J['J3']['verdict']=dict(harm={Ab:'four times the training does not remove the harm either',Z0:'harm found with 1,000 updates and not with 4,000'}.get(z['interval'],'enhancement helps after 4,000 updates, the abstract has to say so' if z['result']==Bl else 'interval below zero, but the runs disagree in sign: no call'),mix='the advice to use the mix also holds after four times the training' if m_['result']==Bl else 'the advice to use the mix is limited to 1,000 updates')
    say('   ->',J['J3']['verdict']['harm'],'|',J['J3']['verdict']['mix'])
    say('\n===== J5 at both amounts of training'); J['verdict']={}
    for a in('dual','late'):
        x={u_:J[str(u_)].get(a,{}) for u_ in(1000,4000)}; j5=[(x[u_].get('J5') or {}).get('result') for u_ in(1000,4000)]; j7=[(x[u_].get('J7') or {}).get('result') for u_ in(1000,4000)]
        if None in j5: J['verdict'][a]=dict(J5=j5,reading='not complete'); say(f'{a}: not complete',j5); continue
        ch=D.full([(1,4000,a,'pair'),(-1,4000,'fte','mix50'),(-1,1000,a,'pair'),(1,1000,'fte','mix50')],97.5); cr=D.full([(1,4000,a,'pair'),(-1,1000,'fte','mix50')],97.5)
        full3=all(x[u_][k] and x[u_][k]['n_runs']==3 for u_ in(1000,4000) for k in('J5','J7')); cost=[f'{u_} updates' for u_ in(1000,4000) if (x[u_].get('clean') or {}).get('interval')==Ab]
        V=dict(J5=j5,J7=j7,change=ch,cross=cr,reading=READ.get(tuple(j5),'no call, too few runs'),depends_on_training=ch['result'] in(Bl,Ab),better_after_longer_training=cr['result']==Bl,cost_on_clean_speech=cost,claim_in_abstract=bool(full3 and j5==[Bl]*2 and j7==[Bl]*2)); J['verdict'][a]=V
        say(f'{a}: J5 with 1,000 updates {j5[0]}, with 4,000 updates {j5[1]} -> {V["reading"]}'); say('   J7 (against the recogniser tuned on the mix):',j7,'(runs of ftm missing)' if None in j7 else ''); say('   change of J5 from 1,000 to 4,000 updates:',fm(ch),'| "depends on the amount of training" may be written:',V['depends_on_training'])
        say('   this arm with 4,000 updates minus fte on the mix with 1,000 updates (added before results):',fm(cr),'| "better after longer training" may be written:',V['better_after_longer_training']); say('   cost on clean speech:',cost or 'none by the interval','| may be called better than the fixed mix in the abstract (J5 and J7 below zero at both amounts, three runs each):',V['claim_in_abstract'])
    say('\nNo correction for the number of comparisons, apart from the 97.5% intervals of J5, its change, the comparison across the two amounts and J7 (two arms).')
    open(OUT+'/long_stats.txt','w',encoding='utf-8').write('\n'.join(lines)+'\n'); json.dump(J,open(OUT+'/long_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float)
if __name__=='__main__': main()
