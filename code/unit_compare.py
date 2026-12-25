# Lists every interval of the paper's statistics whose verdict (interval above zero, below zero, or including zero) differs between the bootstrap over speakers (used in the paper) and the bootstrap over sentences (under which the earlier tests were registered).
# usage: unit_compare.py <folder with the results computed over sentences> <repo root>   -> results/paper/unit_compare.txt      (compute the first folder in a copy of the repository with VT_UNIT=sentence, see paper/README.md)
import json,sys,os
A,R=sys.argv[1:3]; F=['paper/asr_stats.json','paper/tone_stats.json','mechanism/mech_stats.json','mechanism/mech_extra.json','mechanism/by_noise.json','mechanism/enc_stats.json','mechanism/fill_stats.json','mechanism/split_stats.json','mechanism/large75_stats.json','mechanism/joint_stats.json','mechanism/two_stats.json','mechanism/long_stats.json']
def cells(x,p,o):
    if isinstance(x,list) and x and isinstance(x[0],dict) and 'asr' in x[0]: [cells(r,p+'/'+'|'.join(str(r[k]) for k in('asr','scope','proc','measure')),o) for r in x]
    elif isinstance(x,dict):
        if 'lo' in x and 'hi' in x and x['lo'] is not None: o[p]=(x.get('diff',x.get('v')),x['lo'],x['hi'])
        elif isinstance(x.get('ci'),list) and len(x['ci'])==2 and all(isinstance(q,(int,float)) for q in x['ci']): o[p]=(x.get('diff',x.get('v',x.get('mean'))),*x['ci'])
        for k,v in x.items():
            if isinstance(v,(dict,list)): cells(v,p+'/'+str(k),o)
side=lambda r:'above' if r[1]>0 else 'below' if r[2]<0 else 'includes zero'; L=[]; n=0; w=[]
for f in F:
    a,b={},{}; cells(json.load(open(f'{A}/results/{f}')),'',a); cells(json.load(open(f'{R}/results/{f}')),'',b); k=[q for q in b if q in a and a[q][0] is not None]; n+=len(k); w+=[(b[q][2]-b[q][1])/(a[q][2]-a[q][1]) for q in k if a[q][2]>a[q][1]]
    for q in k:
        assert abs(a[q][0]-b[q][0])<1e-6,(f,q,a[q],b[q])
        if side(a[q])!=side(b[q]): L.append(f'{f}{q}: {b[q][0]:+.2f} | speakers [{b[q][1]:+.2f}, {b[q][2]:+.2f}] {side(b[q])} | sentences [{a[q][1]:+.2f}, {a[q][2]:+.2f}] {side(a[q])}')
w.sort(); T=[f'{n} intervals compared; point estimates identical; width over speakers divided by width over sentences: median {w[len(w)//2]:.2f}, 5% to 95% {w[len(w)//20]:.2f} to {w[-len(w)//20]:.2f}; {len(L)} intervals change their verdict:']+L
open(R+'/results/paper/unit_compare.txt','w',encoding='utf-8').write('\n'.join(T)+'\n'); print('\n'.join(T[:1])); print(len(L))
