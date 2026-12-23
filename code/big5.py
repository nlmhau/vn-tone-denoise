import sys,glob,json,pickle,re
src=open(sys.path[0]+'/ana.py').read().split('rows=[]')[0]; exec(src); PARTS=open(sys.path[0]+'/seg.py').read(); exec(PARTS[PARTS.index('ON='):PARTS.index('R=[]')])
from sklearn.ensemble import ExtraTreesClassifier
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
tr=[]
for f in glob.glob(W+'/tone_*.pkl'): tr+=pickle.load(open(f,'rb'))[0]
m=ExtraTreesClassifier(500,min_samples_leaf=2,max_features=.3,class_weight='balanced_subsample',n_jobs=4,random_state=0).fit(np.vstack([a[1] for a in tr]),np.concatenate([a[2] for a in tr]))
rows=[];X=[];tn=[]
for f in glob.glob(W+'/big/*.pkl'):
    i=f.split('/')[-1][:-4]; H=json.load(open(f'{W}/big/{i}.pho.json'))
    for d,F,l in pickle.load(open(f,'rb')):
        k=f"{d['noise']}_{d['snr']}_{d['proc']}"; r={**d,'ref':cl(d['ref'])}; r['pho']=H[k]
        for a,h in(('zip',d['hyp']),('pho',H[k])):
            o,ins=ali(r['ref'],cl(h)); r[a+'_n']=len(o); r[a+'_e']=sum(x!=y for x,y in o)+ins; r[a+'_ins']=ins; r[a+'_dele']=sum(y is None for x,y in o)
            q=dict(onset=0,vowel=0,coda=0,tone=0)
            for x,y in o:
                if y is not None and x!=y:
                    for nm,s_,t_ in zip(('onset','vowel','coda'),parts(x[0]),parts(y[0])): q[nm]+=s_!=t_
                    q['tone']+=x[1]!=y[1]
            r.update({f'{a}_{z}':v for z,v in q.items()})
        r['tone_n']=len(l); r['tone_k']=0; rows.append(r)
        if F is not None: X.append(F); tn+=[(len(rows)-1,t) for t in l]
P_=m.predict(np.vstack(X)); TT=[]
for (j,t),p in zip(tn,P_): rows[j]['tone_k']+=p==t; TT.append((rows[j]['noise'],rows[j]['proc'],t,p==t))
d=pd.DataFrame(rows); d.to_json(W+'/big_results.jsonl',orient='records',lines=True,force_ascii=False)
print('sentences',d.i.nunique(),'clips',len(d),'words',d[d.proc=='clean'].zip_n.sum(),'tone syllables',d[d.proc=='clean'].tone_n.sum(),'dups',d.duplicated(['i','noise','snr','proc']).sum())
MET={'zip WER':('zip_e','zip_n'),'pho WER':('pho_e','pho_n'),'tone acc':('tone_k','tone_n')}
PR=['noisy','gtcrn','dpdfnet2','mix50']
def tab(x,t):
    print('\n##',t)
    for k,(a,b) in MET.items(): g=x.groupby(['noise','snr','proc'])[[a,b]].sum(); print(k); print((100*g[a]/g[b]).unstack().reindex(columns=['clean']+PR).round(1).to_string())
def test(x,unit,t):
    U=np.sort(x[unit].unique()); B=np.random.default_rng(0).integers(len(U),size=(5000,len(U))); print('\n--',t,'units',len(U))
    for k,(a,b) in MET.items():
        P={p:y.groupby(unit)[[a,b]].sum().reindex(U).fillna(0).values for p,y in x.groupby('proc')}; q=lambda z:100*z[:,0][B].sum(1)/z[:,1][B].sum(1); o=lambda z:100*z[:,0].sum()/z[:,1].sum(); s=[]
        for p in PR[1:]: e=q(P[p])-q(P['noisy']); s.append(f'{p} {o(P[p])-o(P["noisy"]):+.1f} [{np.percentile(e,2.5):+.1f},{np.percentile(e,97.5):+.1f}]')
        print(f'{k:9s} noisy {o(P["noisy"]):.1f} |',' | '.join(s))
tab(d,'ALL'); N=d[d.noise!='none']; test(N,'i','PRIMARY pooled, all corpora')
for (nz,s),x in N.groupby(['noise','snr']): test(x,'i',f'{nz} {s} dB')
for c,x in N.groupby('corpus'): test(x,'i','corpus '+c)
test(N[N.corpus=='vivos'],'spk','VIVOS, speaker-level')
print('\nerrors per 100 words'); g=N.groupby(['noise','proc']).sum(numeric_only=True)
for a in('zip','pho'): print(a); print((100*g[[f'{a}_{z}' for z in('ins','dele','onset','vowel','coda','tone')]].div(g[a+'_n'],axis=0)).round(1).to_string())
z=pd.DataFrame(TT,columns=['noise','proc','tone','ok']); print('\ntone recall %'); print((100*z.pivot_table(index='tone',columns=['noise','proc'],values='ok')).round(0).to_string()); print('STOI/PESQ'); print(N.groupby(['noise','snr','proc'])[['stoi','pesq']].mean().unstack().round(2).to_string())
