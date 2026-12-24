# Tests J5 and J6 (amendment 8) and J7 (amendment 10) of docs/protocol_mechanism.md with 1,000 updates: recognisers that read the noisy and the enhanced signal together.
# 'dual' = early fusion (both spectrograms into the first layer), 'late' = late fusion (both signals through the encoder, the decoder attends to both); 'ftm' = control, tuned on clean speech and the fixed 50% mix.
# usage: two_ana.py <repo root> [--two folder] [--joint folder] [--out folder] [--incomplete]      each folder holds run0, run1, run2 (run r = seed r)
#   defaults: results/mechanism/two (dual, late, ftm), results/mechanism/joint (ftn, fte), results/mechanism   -> two_stats.json, two_stats.txt
# Without --incomplete nothing is analysed unless all three runs of dual, late, ftn and fte are there. The rules are in streams.py. With 4,000 updates: long_ana.py
import sys,argparse
p_=argparse.ArgumentParser(); p_.add_argument('root'); [p_.add_argument('--'+n) for n in('two','joint','out')]; p_.add_argument('--incomplete',action='store_true'); O_=p_.parse_args(); sys.argv=['x',O_.root]
from streams import *; import streams as st_
def main():
    M=O_.root+'/results/mechanism'; TW,JN,OUT=O_.two or M+'/two',O_.joint or M+'/joint',O_.out or M; lines=[]
    def say(*a): print(*a); lines.append(' '.join(map(str,a)))
    U=1000; D=Runs({(U,g):TW if g in('dual','late','ftm') else JN for g in ARM},say,[(U,g) for g in('ftn','fte','dual','late')],O_.incomplete)
    J=dict(updates=U,have={g:D.have.get((U,g),[]) for g in ARM},skipped={f'{g} {r}':v for (_,g,r),v in D.skip.items()},log={f'{r} {g}':{k:l[k] for k in('dev','streams','decoder') if k in l} for (_,g,r),l in D.log.items()})
    J['wer']=head(D,[U],say)[str(U)]; J['machine']=machine([TW,JN],say); J.update(tests(D,U,say)); say('\nNo correction for the number of comparisons, apart from the 97.5% intervals of J5 and J7 (two arms).')
    open(OUT+'/two_stats.txt','w',encoding='utf-8').write('\n'.join(lines)+'\n'); json.dump(J,open(OUT+'/two_stats.json','w',encoding='utf-8'),indent=0,ensure_ascii=False,default=float)
if __name__=='__main__': main()
