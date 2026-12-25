# analyse.py <folder with the files nghe_*.json> <key.json> [out folder]: scores the listening test by the rules of docs/protocol_listening.md. The files come from listeners' computers: they are read as data only.
import sys,os,json,glob,numpy as np
from scipy.stats import t
def load(folder,key):
    K={x['k']:x for x in json.load(open(key,encoding='utf-8'))}; L=[];out=[]
    for f in sorted(glob.glob(folder+'/nghe_*.json')):
        r=json.load(open(f,encoding='utf-8')); A={}
        for a in r['ans']:
            x=K[str(a['k'])]; v=int(a['v']); c=int(a['a']); assert 0<=c<6 and v in(0,1); ok=c==x['correct']; m=ok or (x['task']=='tone' and {c,x['correct']}=={3,4}); A[x['k']]=(v,ok,m)       # m: hỏi and ngã count as one tone
        why=[]; chk=[A[k][2] for k in A if K[k]['use']=='check']; n=sum(K[k]['use']=='test' for k in A)
        if n<sum(x['use']=='test' for x in K.values()): why.append(f'only {n} test items answered')
        if r['native']!='yes': why.append('not a native speaker')
        if r['hearing_problem']!='no': why.append('hearing problem')
        if sum(chk)<9: why.append(f'only {sum(chk)} of {len(chk)} clean items right')
        (out if why else L).append((r['code'],why) if why else dict(code=r['code'],region=r['region'],device=r['device'],list=r['list'],check=sum(chk),A=A))
    assert len({x['code'] for x in L})==len(L),'two files with the same code'; return K,L,out
def table(K,L,task,m,noise=None):                                   # answers right: listeners x items x versions, nan = not heard
    I=[k for k,x in K.items() if x['use']=='test' and x['task']==task and noise in(None,x['noise'])]; T=np.full((len(L),len(I),2),np.nan)
    for a,l in enumerate(L):
        for b,k in enumerate(I): v,ok,mg=l['A'][k]; T[a,b,v]=mg if m else ok
    return T
def effect(T):
    """mean over items of (share right, enhanced - share right, noisy), which does not depend on equal list sizes, and what is needed for its standard error with listeners and items both counted as samples
    (two-way clustered variance, Cameron, Gelbach and Miller 2011: variance over items + variance over listeners - variance of single answers)"""
    M=~np.isnan(T); n=M.sum(0); assert (n>1).all(),'every item needs at least two listeners per version'; X=np.where(M,T,0); r=X.sum(0)/n; d=r[:,1]-r[:,0]; I=len(d); G=np.where(M,X-r,0)*np.array([-1,1])/(n*I)
    return dict(D=100*d.mean(),level=100*r.mean(0),VI=1e4*((d-d.mean())**2).sum()/I/(I-1),listener=100*G.sum((1,2)),VE=1e4*((G**2).sum(0)*n/(n-1)).sum(),I=I)
def result(*E):                                                     # one effect, or the difference of two effects (other items, same listeners)
    g=E[0]['listener']-(E[1]['listener'] if len(E)>1 else 0); a=len(g); VL=a/(a-1)*(g**2).sum(); VI=sum(e['VI'] for e in E); V=max(VI,VL,VI+VL-sum(e['VE'] for e in E)); D=E[0]['D']-(E[1]['D'] if len(E)>1 else 0); df=min([a]+[e['I'] for e in E])-1; q=t.ppf(.975,df)*V**.5
    return dict(est=float(D),lo=float(D-q),hi=float(D+q),p=float(2*t.sf(abs(D)/V**.5,df)))
def run(folder,key,out=None):
    K,L,bad=load(folder,key); S={}; print('listeners kept',len(L),'| lists',{q:sum(x['list']==q for x in L) for q in 'AB'},'| regions',{q:sum(x['region']==q for x in L) for q in('bac','trung','nam')},'| headphones',sum(x['device']=='headphones' for x in L),'| left out',bad)
    if min(sum(x['list']==q for x in L) for q in 'AB')<2: print('at least two listeners per list are needed'); return
    A,B=effect(table(K,L,'tone',True)),effect(table(K,L,'onset',True)); lt,lo=A['level'],B['level']
    S['L1 tone, enhanced - noisy']=result(A); S['L2 onset, enhanced - noisy']=result(B); S['L3 change of tone - change of onset']=result(A,B); q=sorted(S,key=lambda k:S[k]['p']); run_=0
    for i,k in enumerate(q): run_=max(run_,min(1,S[k]['p']*(len(q)-i))); S[k]['p_holm']=run_
    sign={'L1':1,'L2':-1,'L3':1}
    for k in S: S[k]['met']=bool(S[k]['p_holm']<.05 and S[k]['est']*sign[k[:2]]>0 and S[k]['lo']*S[k]['hi']>0)
    print(f'share right (%): tone noisy {lt[0]:.1f}, enhanced {lt[1]:.1f} | onset noisy {lo[0]:.1f}, enhanced {lo[1]:.1f}')
    for q in('tone','onset'):
        for n in('babble','env'): S[f'exploratory: {q}, {n}']=result(effect(table(K,L,q,True,n)))
    S['exploratory: tone, all six tones apart']=result(effect(table(K,L,'tone',False)))
    for k,v in S.items(): print(f"{k:45s} {v['est']:+.1f} [{v['lo']:+.1f}, {v['hi']:+.1f}]"+(f"  p after Holm {v['p_holm']:.4f}  {'MET' if v['met'] else 'not met'}" if 'met' in v else ''))
    if out: json.dump(dict(listeners=len(L),left_out=len(bad),levels=dict(tone=list(map(float,lt)),onset=list(map(float,lo))),stats=S),open(out+'/listening_stats.json','w'),indent=1)
    return S
if __name__=='__main__': run(*sys.argv[1:4])
