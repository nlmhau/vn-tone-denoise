"""Recompute headline WERs from the raw transcripts in results/ and compare with the numbers quoted in docs/02_findings.md."""
import os,re,json,sys,unicodedata as u
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.argv=['x',R]; exec(open(R+'/code/ana.py',encoding='utf-8').read().split('rows=[]')[0])
cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',h.lower()))).strip()
def wer(f,sel,strip=True):
    e=n=0
    for l in open(f'{R}/results/{f}',encoding='utf-8'):
        r=json.loads(l)
        if all(r.get(k)==v for k,v in sel.items()): o,i=ali(r['ref'],cl(r['hyp']) if strip else r['hyp']); e+=sum(a!=b for a,b in o)+i; n+=len(o)
    return 100*e/n
S=lambda nz,s,p:dict(noise=nz,snr=s,proc=p)
C=[('res_all.jsonl',S('none',99,'clean'),6.0),('res_all.jsonl',S('env',0,'noisy'),12.0),('res_all.jsonl',S('env',0,'gtcrn'),19.6),('res_all.jsonl',S('babble',0,'noisy'),30.2),('res_all.jsonl',S('babble',0,'dpdfnet2'),44.5),
   ('pho_all.jsonl',S('none',99,'clean'),6.9),('pho_all.jsonl',S('babble',0,'noisy'),45.7),('pho_all.jsonl',S('babble',0,'mix50'),42.5),('pho_all.jsonl',S('babble',0,'gtcrn'),65.3),
   ('whisper_small_all.jsonl',S('none',99,'clean'),22.0),('whisper_small_all.jsonl',S('babble',0,'gtcrn'),137.3),
   ('mix_all.jsonl',dict(noise='env',snr=0,enh='dpdfnet2',a=.75),10.0),('adev_all.jsonl',dict(proc='fixed_0.5'),13.5),('atz_all.jsonl',dict(proc='tfsnr_0.5_0.9_up'),13.4),('atp_all.jsonl',dict(proc='fixed_0.5'),22.5)]
bad=0
for f,s,x in C:
    w=wer(f,s); ok=abs(w-x)<=.06; bad+=not ok; print('OK  ' if ok else 'FAIL',f,s,f'{w:.2f}','expected',x)
import collections
A=collections.defaultdict(lambda:collections.Counter())
for l in open(R+'/results/results_500.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r['noise']!='none': A[r['proc']].update({k:r[k] for k in('zip_e','zip_n','pho_e','pho_n','tone_k','tone_n')})
for m,a,b,X in(('500 zipformer WER','zip_e','zip_n',dict(noisy=12.0,gtcrn=17.5,dpdfnet2=15.4,mix50=11.5)),('500 PhoWhisper WER','pho_e','pho_n',dict(noisy=19.0,gtcrn=28.2,dpdfnet2=22.8,mix50=17.3)),('500 tone accuracy','tone_k','tone_n',dict(noisy=33.2,gtcrn=42.4,dpdfnet2=53.0,mix50=40.3))):
    for p,x in X.items(): w=100*A[p][a]/A[p][b]; ok=abs(w-x)<=.1; bad+=not ok; print('OK  ' if ok else 'FAIL',m,p,f'{w:.2f}','expected',x)
T=collections.defaultdict(collections.Counter); V={'A prosodic':dict(clean=83.0,noisy=63.4,gtcrn=69.9,dpdfnet2=77.4,mix50=71.2),'B spectral':dict(clean=80.5,noisy=64.3,gtcrn=65.7,dpdfnet2=72.9,mix50=69.2),'C both':dict(clean=83.5,noisy=64.0,gtcrn=69.5,dpdfnet2=75.9,mix50=71.1),'ET v1 features':dict(clean=76.8,noisy=46.0,gtcrn=56.4,dpdfnet2=69.8,mix50=55.9)}
for l in open(R+'/results/tone_v2/tone_v2_500.jsonl',encoding='utf-8'):
    r=json.loads(l); k='clean' if r['noise']=='none' else r['proc']; T[k].update({v:r[v] for v in V}); T[k]['n']+=r['tone_n']
for v,X in V.items():
    for p,x in X.items(): w=100*T[p][v]/T[p]['n']; ok=abs(w-x)<=.06; bad+=not ok; print('OK  ' if ok else 'FAIL','500 tone v2',v,p,f'{w:.2f}','expected',x)
O=collections.defaultdict(collections.Counter)
for l in open(R+'/results/tone_v2/tone_v2_own.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r['noise']!='none': O[r['proc']].update({k:v for k,v in r.items() if k.endswith('_ok') or k=='tone_n'})
for v,X in dict(C=dict(noisy=63.5,gtcrn=68.8,dpdfnet2=75.4,mix50=70.7),A=dict(noisy=63.1,gtcrn=69.4,dpdfnet2=77.0,mix50=70.8),B=dict(noisy=64.1,gtcrn=65.1,dpdfnet2=72.6,mix50=68.8)).items():
    for p,x in X.items(): w=100*O[p][v+'_own_ok']/O[p]['tone_n']; ok=abs(w-x)<=.06; bad+=not ok; print('OK  ' if ok else 'FAIL','500 tone v2, own boundaries',v,p,f'{w:.2f}','expected',x)
# HarmoChrono on the 500 set: plain Levenshtein WER, written independently of code/hc_score.py
import csv,re,unicodedata,gzip
_cl=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',unicodedata.normalize('NFC',str(h).lower()))).strip().split()
def _ed(r,h):
    d=list(range(len(h)+1))
    for i,a in enumerate(r,1):
        p=d; d=[i]
        for j,b in enumerate(h,1): d.append(min(p[j-1]+(a!=b),p[j]+1,d[j-1]+1))
    return d[-1]
_ref=[_cl(r['txt']) for r in csv.DictReader(open(R+'/results/list_500.csv',encoding='utf-8'))]
for f,X in (('zipformer_hc_500',dict(hc=14.0,mix50hc=11.5)),('pho_fp16_500',dict(noisy=18.8,hc=21.3,mix50hc=17.5)),('whisper_large_v3_hc_500',dict(noisy=19.9,hc=23.3,mix50hc=18.5))):
    E=collections.Counter();N=collections.Counter()
    for l in open(R+f'/results/harmochrono/{f}.jsonl',encoding='utf-8'):
        r=json.loads(l); i,c=r['k'].split('|'); p=c.split('_')[2]
        if p in X: E[p]+=_ed(_ref[int(i)],_cl(r['hyp'])); N[p]+=len(_ref[int(i)])
    for p,x in X.items(): w=100*E[p]/N[p]; ok=abs(w-x)<=.1; bad+=not ok; print('OK  ' if ok else 'FAIL','HarmoChrono WER',f,p,f'{w:.2f}','expected',x)
K=collections.Counter();M=collections.Counter()
for r in csv.DictReader(gzip.open(R+'/results/harmochrono/hc_tone_syllables.csv.gz','rt')):
    p=r['cond'].split('_')[2]; M[p]+=1
    for v in 'ABC': K[p,v]+=r[v+'_clean']==r['ref']
for (p,v),x in {('hc','C'):74.2,('hc','A'):76.8,('hc','B'):69.7,('mix50hc','C'):70.4}.items(): w=100*K[p,v]/M[p]; ok=abs(w-x)<=.06; bad+=not ok; print('OK  ' if ok else 'FAIL','HarmoChrono tone',v,p,f'{w:.2f}','expected',x)
# Mechanism tests (docs/protocol_mechanism.md): point estimates recounted from the stored predictions, without code/mech_ana.py
import numpy as np
_m=np.load(R+'/results/mechanism/mech_pred.npz'); _nm=[str(x) for x in _m['names']]; _cn=np.array([str(x) for x in _m['conds']])[_m['row'][:,1]]; _nz=np.array([not c.startswith('none') for c in _cn]); _pr=np.array([c.split('_')[2] for c in _cn]); _col=dict(tone=3,onset=4,vowel=5,coda=6)
def _acc(name,p):
    s=(_nz|(p=='clean'))&(_pr==p); y=_m['row'][s,_col[name.split('_')[0]]]; h=_m['pred_clean'][s,_nm.index(name)]; k=y>=0; return 100*float((h[k]==y[k]).mean())
def _share(name,p): c,n,e=_acc(name,'clean'),_acc(name,'noisy'),_acc(name,p); return 100*(e-n)/(c-n)
def chk(what,v,x,tol):
    global bad
    ok=abs(v-x)<=tol; bad+=not ok; print('OK  ' if ok else 'FAIL',what,f'{v:.2f}','expected',x)
for p,x in dict(dpdfnet2=9.3,hc=9.6,gtcrn=2.9).items(): chk(f'M1 tone C, natural training, {p} minus noisy',_acc('tone_C_nat',p)-_acc('tone_C_nat','noisy'),x,.06)
for t,x in dict(tone=29,vowel=21,coda=10,onset=-2).items(): chk(f'M2 share of the noise loss recovered by dpdfnet2, {t}',_share(t+'_B_nat','dpdfnet2'),x,.6)
for p,x in dict(noisy=64.0,mix25=67.5,mix50=71.1,mix75=74.4,dpdfnet2=75.9).items(): chk(f'S1 tone C frozen, {p}',_acc('tone_C_frozen',p),x,.06)
# M4 recount: probes on the final encoder layer, from the stored predictions, sentence by sentence, without code/enc_ana.py
for f,X in (('probe_zip_1',dict(tone=(86.7,-1.1),onset=(78.1,-3.2),vowel=(75.3,-1.1),coda=(83.7,-2.2))),('probe_pho_12',dict(tone=(86.8,-.3),onset=(84.0,-4.7),vowel=(81.1,-2.6),coda=(87.2,-2.1))),('probe_large_32',dict(tone=(87.8,-1.2),onset=(85.1,-4.3),vowel=(82.5,-2.8),coda=(88.3,-2.6)))):
    z=np.load(R+f'/results/mechanism/enc/{f}.npz'); cs=[str(c) for c in z['conds']]; H=collections.Counter()
    for (_,c,_q),y,h in zip(z['row'].tolist(),z['y'].tolist(),z['nat'].tolist()):
        k,_s,pr=cs[c].split('_')
        if k!='none' and pr in('noisy','dpdfnet2'):
            H[pr,'n']+=1
            for q,t in enumerate(('tone','onset','vowel','coda')): H[pr,t]+=y[q]==h[q]
    for t,(a,d) in X.items(): x,w=(100*H[pr,t]/H[pr,'n'] for pr in('noisy','dpdfnet2')); ok=abs(x-a)<=.06 and abs(w-x-d)<=.06; bad+=not ok; print('OK  ' if ok else 'FAIL','M4',f,t,f'noisy {x:.2f} change {w-x:+.2f}','expected',a,d)
# the two kinds of noise (exploratory), without code/by_noise.py: tone and segment classifiers B, natural training, and the final encoder layer
_kd=np.array([c.split('_')[0] for c in _cn])
def _ak(name,p,kd): s=((_kd==kd)|(p=='clean'))&(_pr==p); y=_m['row'][s,_col[name.split('_')[0]]]; h=_m['pred_clean'][s,_nm.index(name)]; j=y>=0; return 100*float((h[j]==y[j]).mean())
for kd,X in dict(babble=dict(tone=7.1,onset=-4.7),env=dict(tone=2.5,onset=3.8)).items():
    for t,x in X.items(): chk(f'{kd}: {t} B, natural training, dpdfnet2 minus noisy',_ak(t+'_B_nat','dpdfnet2',kd)-_ak(t+'_B_nat','noisy',kd),x,.06)
for t,x in dict(tone=21,vowel=45).items(): c_,n_,e_=(_ak(t+'_B_nat',p,'env') for p in('clean','noisy','dpdfnet2')); chk(f'env: share of the noise loss recovered by dpdfnet2, {t}',100*(e_-n_)/(c_-n_),x,.6)
for f,X in (('probe_zip_1',((-2.9,.7),(-6.1,-.3),(-.8,-2.9))),('probe_pho_12',((-1.3,.8),(-7.3,-2.2),(-.3,-3.8))),('probe_large_32',((-2.7,.3),(-7.0,-1.7),(-.8,-3.5)))):
    z=np.load(R+f'/results/mechanism/enc/{f}.npz'); cs=np.array([str(c) for c in z['conds']])[z['row'][:,1]]; kp=[c.split('_') for c in cs]; ks,ps=np.array([c[0] for c in kp]),np.array([c[2] for c in kp]); y=z['y']
    dl=lambda reg,q,kd:100*float((z[reg][(ks==kd)&(ps=='dpdfnet2'),q]==y[(ks==kd)&(ps=='dpdfnet2'),q]).mean()-(z[reg][(ks==kd)&(ps=='noisy'),q]==y[(ks==kd)&(ps=='noisy'),q]).mean())
    for q,t in((0,'tone'),(1,'onset')):
        for kd,x in zip(('babble','env'),X[q]): chk(f'{f}, {kd}: {t}, dpdfnet2 minus noisy',dl('nat',q,kd),x,.06)
        chk(f'{f}: {t}, probes also trained on enhanced speech, dpdfnet2 minus noisy',(dl('multi',q,'babble')+dl('multi',q,'env'))/2,X[2][q],.06)
# M5 recount: noise of another sentence added to the DPDFNet2 output, plain Levenshtein distance
for f,o,(a,b) in (('zip','results_500',(16.7,1.3)),('pho','mechanism/mech_pho_fp16',(25.0,2.0))):
    H={}
    for l in gzip.open(R+f'/results/mechanism/fill/fill_{f}.jsonl.gz','rt',encoding='utf-8'): r=json.loads(l); H[r['k']]=r['hyp']
    D={}
    for l in open(R+f'/results/{o}.jsonl',encoding='utf-8'):
        r=json.loads(l)
        if f=='zip' and r['proc']=='dpdfnet2': D[f"{r['i']}|{r['noise']}_{r['snr']}_dpdfnet2"]=r['hyp']
        if f=='pho' and r['k'].endswith('_dpdfnet2'): D[r['k']]=r['hyp']
    w=lambda h,p:(lambda x:100*sum(_ed(_ref[int(k.split('|')[0])],_cl(v)) for k,v in x)/sum(len(_ref[int(k.split('|')[0])]) for k,_ in x))([(k,v) for k,v in h.items() if k.endswith('_'+p)]); x,y=w(H,'fill25'),w(D,'dpdfnet2'); assert len([k for k in H if k.endswith('_fill25')])==len(D)==2000; chk(f'M5 {f}, WER with added noise',x,a,.1); chk(f'M5 {f}, change against DPDFNet2',x-y,b,.06)
# amendment 4 recount: Whisper-large-v3 on the 25% and 75% mixes, Zipformer on another processor
_h={}
for f in('large','zip'):
    for l in gzip.open(R+f'/results/mechanism/large75/large75_{f}.jsonl.gz','rt',encoding='utf-8'): r=json.loads(l); _h[f,r['k']]=r['hyp']
_o={r['k']:r['hyp'] for r in map(json.loads,open(R+'/results/whisper_large_v3_500.jsonl',encoding='utf-8'))}; _w=lambda x:100*sum(_ed(_ref[int(k.split('|')[0])],_cl(v)) for k,v in x)/sum(len(_ref[int(k.split('|')[0])]) for k,_ in x)
_n=_w([(k,v) for k,v in _o.items() if k.endswith('_noisy')]); a,b=(_w([(k,v) for (f,k),v in _h.items() if f=='large' and k.endswith('_'+p)]) for p in('mix25','mix75')); chk('Whisper-large-v3, 25% mix minus noisy',a-_n,-.6,.06); chk('Whisper-large-v3, 75% mix minus noisy',b-_n,-.1,.06); chk('Zipformer on another processor, 50% mix minus noisy',_w([(k,v) for (f,k),v in _h.items() if f=='zip' and k.endswith('_mix50')])-_w([(k,v) for (f,k),v in _h.items() if f=='zip' and k.endswith('_noisy')]),-.6,.06)
# amendment 5 recount (M6): only the noise or only the speech of the 75% mix added to the DPDFNet2 output
for f,o,e1,e2 in(('zip','results_500',4.0,-9.0),('pho','mechanism/mech_pho_fp16',5.9,-14.3),('large','whisper_large_v3_500',5.7,-15.1)):
    _p={}
    for l in gzip.open(R+f'/results/mechanism/split/split_{f}.jsonl.gz','rt',encoding='utf-8'): r=json.loads(l); _p[r['k']]=r['hyp']
    _d=[(f"{r['i']}|{r['noise']}_{r['snr']}_dpdfnet2",r['hyp']) for r in map(json.loads,open(R+f'/results/{o}.jsonl',encoding='utf-8')) if r['proc']=='dpdfnet2'] if f=='zip' else [(r['k'],r['hyp']) for r in map(json.loads,open(R+f'/results/{o}.jsonl',encoding='utf-8')) if r['k'].endswith('_dpdfnet2')]; assert len(_d)==2000; x,y=([(k,v) for k,v in _p.items() if k.endswith(q)] for q in('_noi25','_spk25')); assert len(x)==len(y)==2000; chk(f'M6 {f}, only the noise',_w(x)-_w(_d),e1,.06); chk(f'M6 {f}, only the speech',_w(y)-_w(_d),e2,.06)
NRUN=3; XJ=dict(j1p=.2,j1z=0.0,jtp=.5,jtz=.2,j3=1.7,j3rel=4.2,j4=-1.5,m50=-1.3,e50=-2.1,lg=-.5,lt=-.8,tg=-1.1,tt=1.6,tz=11.5,tp=17.4,tl=18.7,fn=16.5,fd=18.7,jf=15.0)
# joint training recount (amendments 3, 6 and 7): mean over the training runs, plain Levenshtein distance on the stored transcripts, without code/joint_ana.py
# (the paper counts the spellings "qui" and "quy" as one syllable, the plain count does not: absolute values may differ by 0.1, differences hardly)
import glob
_rr=sorted(glob.glob(R+'/results/mechanism/joint/run*')); _in=lambda h,p:[(k,v) for k,v in h.items() if k.endswith('_'+p) and '|none' not in k]; chk('joint training, number of runs',len(_rr),NRUN,0)
def _jw(f,p):                                                    # mean WER over the runs that have this kind of transcript
    o=[]
    for d in _rr:
        if os.path.exists(f'{d}/{f}.jsonl.gz'): x=_in({r['k']:r['hyp'] for r in map(json.loads,gzip.open(f'{d}/{f}.jsonl.gz','rt',encoding='utf-8'))},p); assert len(x)==2000,(d,f,p,len(x)); o.append(_w(x))
    assert len(o)==(1 if f.startswith('large') else len(_rr)),(f,len(o)); return sum(o)/len(o)
def _jt(g,v): return sum(100*float((z['pred'][:,'ABC'.index(v)]==z['ref']).mean()) for z in (np.load(f'{d}/tone_{g}.npz') for d in _rr))/len(_rr)
_pm={r['k']:r['hyp'] for r in map(json.loads,open(R+'/results/mechanism/mech_pho_fp16.jsonl',encoding='utf-8'))}; _p5,_pn,_pd=(_w(_in(_pm,p)) for p in('mix50','noisy','dpdfnet2'))
_zm=collections.defaultdict(list)
for r in map(json.loads,open(R+'/results/results_500.jsonl',encoding='utf-8')):
    if r['noise']!='none': _zm[r['proc']].append((f"{r['i']}|x",r['hyp']))
_z5=_w(_zm['mix50'])
for what,v_,x_ in(('J1 PhoWhisper, gate minus 50% mix',_jw('pho_jgate','jgate')-_p5,XJ['j1p']),('J1 Zipformer, gate minus 50% mix',_jw('zip_jgate','jgate')-_z5,XJ['j1z']),('gate with tone loss minus 50% mix, PhoWhisper',_jw('pho_jtone','jtone')-_p5,XJ['jtp']),('gate with tone loss minus 50% mix, Zipformer',_jw('zip_jtone','jtone')-_z5,XJ['jtz']),
  ('J3, tuned on enhanced speech, DPDFNet2 minus noisy',_jw('own_fte','dpdfnet2')-_jw('own_fte','noisy'),XJ['j3']),('released PhoWhisper, DPDFNet2 minus noisy',_pd-_pn,XJ['j3rel']),('J4, joint on its gate output minus tuned on noisy, on noisy',_jw('own_jfull','jfull')-_jw('own_ftn','noisy'),XJ['j4']),('tuned on noisy, 50% mix minus noisy',_jw('own_ftn','mix50')-_jw('own_ftn','noisy'),XJ['m50']),
  ('tone C, gate minus 50% mix',_jt('jgate','C')-_acc('tone_C_frozen','mix50'),XJ['tg']),('tone C, gate with tone loss minus 50% mix',_jt('jtone','C')-_acc('tone_C_frozen','mix50'),XJ['tt'])): chk(what,v_,x_,.06)
for what,v_,x_ in(('table: Zipformer on the gate',_jw('zip_jgate','jgate'),XJ['tz']),('table: PhoWhisper on the gate',_jw('pho_jgate','jgate'),XJ['tp']),('table: Whisper-large-v3 on the gate',_jw('large_jgate','jgate'),XJ['tl']),('table: tuned on noisy, on noisy',_jw('own_ftn','noisy'),XJ['fn']),('table: tuned on enhanced, on DPDFNet2',_jw('own_fte','dpdfnet2'),XJ['fd']),('table: joint, on its gate output',_jw('own_jfull','jfull'),XJ['jf'])): chk(what,v_,x_,.16)
_l5=_w(_in(_o,'mix50')); chk('tuned on enhanced speech, 50% mix minus noisy',_jw('own_fte','mix50')-_jw('own_fte','noisy'),XJ['e50'],.06); chk('Whisper-large-v3 (one run), gate minus 50% mix',_jw('large_jgate','jgate')-_l5,XJ['lg'],.06); chk('Whisper-large-v3 (one run), gate with tone loss minus 50% mix',_jw('large_jtone','jtone')-_l5,XJ['lt'],.06)
# two-stream recount (amendment 8, tests J5 and J6): mean over the training runs, plain Levenshtein distance on the stored transcripts, without code/two_ana.py
XT={'arms':('dual','late'),('dual','j5'):1.22,('dual','nn'):-1.68,('dual','ftn'):-.44,('dual','pair'):16.07,('dual','nnl'):17.75,('late','j5'):.22,('late','nn'):-1.46,('late','ftn'):-1.44,('late','pair'):15.07,('late','nnl'):16.53}          # values of results/mechanism/two_stats.txt
_tr=sorted(glob.glob(R+'/results/mechanism/two/run*')); chk('two-stream recognisers, number of runs',len(_tr),NRUN,0)
def _tw(a_,p):
    o=[]
    for d in _tr: x=_in({r['k']:r['hyp'] for r in map(json.loads,gzip.open(f'{d}/own_{a_}.jsonl.gz','rt',encoding='utf-8'))},p); assert len(x)==2000,(d,a_,p,len(x)); o.append(_w(x))
    return sum(o)/len(o)
for a_ in XT['arms']:
    chk(f'J5 {a_}: both signals minus the model tuned on enhanced speech on the 50% mix',_tw(a_,'pair')-_jw('own_fte','mix50'),XT[a_,'j5'],.06); chk(f'J6 {a_}: both signals minus the noisy signal on both inputs',_tw(a_,'pair')-_tw(a_,'nn'),XT[a_,'nn'],.06)
    chk(f'J6 {a_}: both signals minus the model tuned on noisy speech, on noisy speech',_tw(a_,'pair')-_jw('own_ftn','noisy'),XT[a_,'ftn'],.06); chk(f'table: {a_} on both signals',_tw(a_,'pair'),XT[a_,'pair'],.16); chk(f'table: {a_} with the noisy signal on both inputs',_tw(a_,'nn'),XT[a_,'nnl'],.16)
# replication recount (docs/protocol_replication.md): plain Levenshtein distance on the stored transcripts and plain tone accuracy from the stored decisions, without code/rep_ana.py
XR={'nR':300,'nN':300,('h1','gtcrn'):4.4,('h1','dpdfnet2'):8.9,('zip','gtcrn'):6.1,('zip','dpdfnet2'):4.3,('zip','mix50'):-.8,('pho','gtcrn'):9.4,('pho','dpdfnet2'):4.9,('pho','mix50'):-1.9,('whi','gtcrn'):9.6,('whi','dpdfnet2'):5.3,('whi','mix50'):-3.,('North','tone'):8.6,('Central','tone'):7.1,('South','tone'):11.,('North','zip'):4.7,('Central','zip'):4.7,('South','zip'):3.5,('North','pho'):5.6,('Central','pho'):5.1,('South','pho'):4.,('NV','tone'):2.1,('NF','tone'):2.,('NV','zip','dpdfnet2'):.4,('NV','zip','mix50'):0.,('NF','zip','dpdfnet2'):.5,('NF','zip','mix50'):0.,('NV','pho','dpdfnet2'):.1,('NV','pho','mix50'):-.5,('NF','pho','dpdfnet2'):-.1,('NF','pho','mix50'):0.}
_rp=R+'/results/replication'; _rl=list(csv.DictReader(open(_rp+'/rep_list.csv',encoding='utf-8'))); _rt={r['key']:_cl(r['text']) for r in _rl}; _rg={r['key']:r['region'] for r in _rl}
_rh={n_:{(q_:=json.loads(l))['k']:q_['hyp'] for l in open(f'{_rp}/{f}',encoding='utf-8')} for n_,f in(('zip','rep_zip.jsonl'),('pho','rep_pho_fp16.jsonl'),('whi','rep_whisper_large_v3.jsonl'))}
def _rw(n_,part,p,reg=None):                                     # WER of one recogniser on the clips of one processing (clean clips left out), optionally one region
    x=[(k.split('|')[0],v_) for k,v_ in _rh[n_].items() if k.startswith(part+'_') and k.endswith('_'+p) and '|none' not in k and (reg is None or _rg[k.split('|')[0]]==reg)]; return 100*sum(_ed(_rt[k],_cl(v_)) for k,v_ in x)/sum(len(_rt[k]) for k,_ in x)
_ts=collections.defaultdict(lambda:[0,0])
for r in csv.DictReader(gzip.open(_rp+'/rep_tone_syllables.csv.gz','rt',encoding='utf-8')):
    if r['cond'].startswith('none'): continue
    for sc_ in(('all',_rg[r['key']]) if r['key'].startswith('R_') else (r['key'].split('_')[0],)): q_=_ts[sc_,r['cond'].split('_')[2]]; q_[0]+=r['C']==r['ref']; q_[1]+=1
_ra=lambda sc_,p:100*_ts[sc_,p][0]/_ts[sc_,p][1]
chk('replication, recordings with added noise',sum(r['part']=='R' for r in _rl),XR['nR'],0); chk('replication, recordings without added noise',sum(r['part']!='R' for r in _rl),XR['nN'],0)
for p in('gtcrn','dpdfnet2'): chk(f'R-H1 tone C, {p} minus noisy',_ra('all',p)-_ra('all','noisy'),XR['h1',p],.06)
for n_ in('zip','pho','whi'):
    for p in('gtcrn','dpdfnet2','mix50'): chk(f'R-H2/R-H3 {n_}, {p} minus noisy',_rw(n_,'R',p)-_rw(n_,'R','noisy'),XR[n_,p],.06)
for g_ in('North','Central','South'):
    chk(f'{g_}: tone C, DPDFNet2 minus noisy',_ra(g_,'dpdfnet2')-_ra(g_,'noisy'),XR[g_,'tone'],.06)
    for n_ in('zip','pho'): chk(f'{g_}: {n_}, DPDFNet2 minus noisy',_rw(n_,'R','dpdfnet2',g_)-_rw(n_,'R','noisy',g_),XR[g_,n_],.06)
for s_ in('NV','NF'):
    chk(f'{s_}: tone C, DPDFNet2 minus unprocessed',_ra(s_,'dpdfnet2')-_ra(s_,'noisy'),XR[s_,'tone'],.06)
    for n_ in('zip','pho'):
        for p in('dpdfnet2','mix50'): chk(f'{s_}: {n_}, {p} minus unprocessed',_rw(n_,s_,p)-_rw(n_,s_,'noisy'),XR[s_,n_,p],.06)
# recount of the longer training and of the control tuned on the mix (amendments 9 and 10, tests J5 and J7): mean over the training runs, plain Levenshtein distance, without code/long_ana.py
XL={'level': {('ftn', 'clean'): 4.77, ('ftn', 'noisy'): 16.26, ('fte', 'noisy'): 17.07, ('fte', 'dpdfnet2'): 18.21, ('fte', 'mix50'): 15.27, ('ftm', 'clean'): 4.93, ('ftm', 'mix50'): 14.99, ('dual', 'nn'): 17.62, ('dual', 'pair'): 15.78, ('late', 'nn'): 16.46, ('late', 'pair'): 14.99}, 'j3': 1.14, 'mixdp': -2.94, ('j5', 'dual'): 0.51, ('j7', 1000, 'dual'): 1.15, ('j7', 4000, 'dual'): 0.79, ('j5', 'late'): -0.28, ('j7', 1000, 'late'): 0.14, ('j7', 4000, 'late'): -0.0}          # values of results/mechanism/long_stats.txt
_lr=sorted(glob.glob(R+'/results/mechanism/long/run*')); chk('4,000 updates, number of runs',len(_lr),NRUN,0)
def _lw(a_,p,dirs):
    o=[]
    for d in dirs:
        h={r['k']:r['hyp'] for r in map(json.loads,gzip.open(f'{d}/own_{a_}.jsonl.gz','rt',encoding='utf-8'))}; x=[(k,v) for k,v in h.items() if '|none' in k] if p=='clean' else _in(h,p); assert len(x)==(500 if p=='clean' else 2000),(d,a_,p,len(x)); o.append(_w(x))
    assert len(o)==NRUN; return sum(o)/len(o)
for (a_,p),v_ in XL['level'].items(): chk(f'table: {a_} with 4,000 updates on {p}',_lw(a_,p,_lr),v_,.16)
chk('J3, 4,000 updates: model tuned on enhanced speech, DPDFNet2 output minus noisy speech',_lw('fte','dpdfnet2',_lr)-_lw('fte','noisy',_lr),XL['j3'],.06); chk('4,000 updates: the same model, 50% mix minus DPDFNet2 output',_lw('fte','mix50',_lr)-_lw('fte','dpdfnet2',_lr),XL['mixdp'],.06)
for a_ in('dual','late'):
    chk(f'J5 {a_}, 4,000 updates: both signals minus the model tuned on enhanced speech on the 50% mix',_lw(a_,'pair',_lr)-_lw('fte','mix50',_lr),XL['j5',a_],.06)
    if ('j7',1000,a_) in XL: chk(f'J7 {a_}, 1,000 updates: both signals minus the model tuned on the mix, on the mix',_lw(a_,'pair',_tr)-_lw('ftm','mix50',_tr),XL['j7',1000,a_],.06); chk(f'J7 {a_}, 4,000 updates',_lw(a_,'pair',_lr)-_lw('ftm','mix50',_lr),XL['j7',4000,a_],.06)
# recount of the plan of 25 December (docs/protocol_intervention.md) from the stored transcripts, decisions and counts: plain Levenshtein distance and plain shares, without code/iv_*.py
XI={('zip', 'A1'): 2.38, ('zip', 'A2'): 1.18, ('zip', 'cO'): 68.1, ('zip', 'cR'): 85.4, ('zip', 'B1'): 20.99, ('zip', 'B2'): 2.59, ('zip', 'rest'): 85.5, ('zip', 'B3'): 8.48, ('zip', 'F20'): 0.76, ('zip', 'H'): 3.4, ('zip', 'V'): 0.62, ('pho', 'A1'): 4.42, ('pho', 'A2'): 2.08, ('pho', 'cO'): 58.1, ('pho', 'cR'): 76.1, ('pho', 'B1'): 24.87, ('pho', 'B2'): 3.24, ('pho', 'rest'): 96.9, ('pho', 'B3'): 14.14, ('pho', 'F20'): 0.44, ('pho', 'H'): 4.31, ('pho', 'V'): 0.82, ('zip', 'XE'): 1.94, ('zip', 'XA'): 0.7, ('zip', 'XB'): 0.84, ('zip', 'XS'): 7.07, ('pho', 'XE'): 2.52, ('pho', 'XA'): 1.56, ('pho', 'XB'): 1.18, ('pho', 'XS'): 12.67, ('zip', 'G'): 0.19, ('pho', 'G'): -1.33, ('large', 'G'): -0.48, ('crepe', 'noisy'): 85.46, ('crepe', 'gtcrn'): 87.55, ('crepe', 'dpdfnet2'): 94.28, ('praat', 'noisy'): 72.22, ('praat', 'gtcrn'): 84.97, ('praat', 'dpdfnet2'): 93.95, ('D1', 'gtcrn'): 4.99, ('D1', 'dpdfnet2'): 12.79, 'D2': 34.1, 'E1': -1.53, 'E2': 1.31}
_ir=R+'/results/intervention/'; _ih=lambda f:{(q_:=json.loads(l))['k']:q_['hyp'] for l in gzip.open(_ir+'raw/'+f,'rt',encoding='utf-8')}
for a_,nm_ in(('zip','Zipformer'),('pho','PhoWhisper')):
    h_=_ih(f'region_{a_}.jsonl.gz'); q_={p:_w(_in(h_,p)) for p in('N','E','rEO','rEM')}; q_['C']=_w([(k,v_) for k,v_ in h_.items() if k.endswith('none_99_C')]); chk(f'A1 {nm_}: noisy speech with enhanced onsets minus noisy speech',q_['rEO']-q_['N'],XI[a_,'A1'],.06); chk(f'A2 {nm_}: enhanced onsets minus an equally long part of the rhymes',q_['rEO']-q_['rEM'],XI[a_,'A2'],.06)
    for s_ in 'OR': chk(f'A {nm_}: share of the gap that clean {dict(O="onsets",R="rhymes")[s_]} close',100*(q_['E']-_w(_in(h_,'cE'+s_)))/(q_['E']-q_['C']),XI[a_,'c'+s_],.6)
    h_=_ih(f'source_{a_}.jsonl.gz'); q_={p:_w(_in(h_,p)) for p in('pEE','pNN','pEC','pNC','pEF','wEE','wCE','wEC')}; chk(f'B1 {nm_}: flat minus own pitch',q_['pEF']-q_['pEE'],XI[a_,'B1'],.06); chk(f'B2 {nm_}: enhanced minus noisy, both with the clean pitch',q_['pEC']-q_['pNC'],XI[a_,'B2'],.06); chk(f'B {nm_}: share of the rise that remains',100*(q_['pEC']-q_['pNC'])/(q_['pEE']-q_['pNN']),XI[a_,'rest'],.6); chk(f'B3 {nm_}: clean source minus clean envelope',q_['wCE']-q_['wEC'],XI[a_,'B3'],.06)
    h_=_ih(f'sweep_{a_}.jsonl.gz'); chk(f'F {nm_}: DPDFNet2 minus noisy at 20 dB',_w(_in(h_,'20_dpdfnet2'))-_w(_in(h_,'20_noisy')),XI[a_,'F20'],.06)
    h_=_ih(f'level_{a_}.jsonl.gz'); chk(f'H {nm_}: DPDFNet2 minus noisy at equal level',_w(_in(h_,'dpdfnet2'))-_w(_in(h_,'noisy')),XI[a_,'H'],.06)
for a_,nm_ in(('zip','Zipformer'),('pho','PhoWhisper')):
    h_=_ih(f'hc_{a_}.jsonl.gz'); q_={p:_w(_in(h_,p)) for p in('N','E','rEO','rEM','pEC','pNC','wCE','wEC')}; chk(f'HarmoChrono {nm_}: enhanced minus noisy',q_['E']-q_['N'],XI[a_,'XE'],.06); chk(f'HarmoChrono {nm_}: enhanced onsets minus an equally long part of the rhymes',q_['rEO']-q_['rEM'],XI[a_,'XA'],.06); chk(f'HarmoChrono {nm_}: enhanced minus noisy, both with the clean pitch',q_['pEC']-q_['pNC'],XI[a_,'XB'],.06); chk(f'HarmoChrono {nm_}: clean source minus clean envelope',q_['wCE']-q_['wEC'],XI[a_,'XS'],.06)
for a_ in('zip','pho','large'):
    h_=_ih(f'vimd75_{a_}.jsonl.gz'); q_={}
    for p in('mix75','noisy'): x_=[(_ed(_rt[k.split('|')[0]],_cl(v_)),len(_rt[k.split('|')[0]])) for k,v_ in h_.items() if k.endswith('_'+p)]; q_[p]=100*sum(min(e_,n_) if a_=='large' else e_ for e_,n_ in x_)/sum(n_ for _,n_ in x_)
    chk(f'G1 {a_}: 75% mix minus noisy on ViMD',q_['mix75']-q_['noisy'],XI[a_,'G'],.06)
_c=collections.Counter()
for r in csv.DictReader(gzip.open(_ir+'counts_vico.csv.gz','rt',encoding='utf-8')): _c[r['asr'],r['arm'],'e']+=int(r['err']); _c[r['asr'],r['arm'],'n']+=int(r['n'])
for a_ in('zip','pho'): chk(f'V1 {a_}: DPDFNet2 minus unprocessed on ViCocktail',100*(_c[a_,'dpdfnet2','e']/_c[a_,'dpdfnet2','n']-_c[a_,'noisy','e']/_c[a_,'noisy','n']),XI[a_,'V'],.06)
_c=collections.Counter()
for r in csv.DictReader(gzip.open(_ir+'pitch_counts.csv.gz','rt',encoding='utf-8')): _c[r['tracker'],r['proc'],'h']+=float(r['hit50']); _c[r['tracker'],r['proc'],'r']+=float(r['ref'])
for t_ in('crepe','praat'):
    for p in('noisy','gtcrn','dpdfnet2'): chk(f'C {t_}: frames within 50 cents of the clean pitch, {p}',100*_c[t_,p,'h']/_c[t_,p,'r'],XI[t_,p],.06)
_z=np.load(_ir+'unseen_pred.npz'); _zn=[str(n_) for n_ in _z['names']]; _zp=np.array([str(c_).split('_')[2] for c_ in _z['conds']])[_z['row'][:,1].astype(int)]
_za=lambda m_,p,col:np.mean([100*float((_z['pred'][_zp==p,_zn.index(n_)]==_z['row'][_zp==p,col]).mean()) for n_ in _zn if n_.rsplit('_',1)[0]==m_])
for p in('gtcrn','dpdfnet2'): chk(f'D1 {p}: tone classifier trained with unseen noise, minus noisy',_za('tone_C_nat_unseen',p,3)-_za('tone_C_nat_unseen','noisy',3),XI['D1',p],.06)
_zs=lambda m_,col:100*(_za(m_,'dpdfnet2',col)-_za(m_,'noisy',col))/(_za(m_,'clean',col)-_za(m_,'noisy',col)); chk('D2: share recovered, tone minus onset',_zs('tone_B_nat_unseen',3)-_zs('onset_B_nat_unseen',4),XI['D2'],.6)
_z=np.load(_ir+'pairs_items.npz'); _zc=np.array([str(s_).split('_')[-1] for s_ in _z['signals']]); _zk=lambda kd,p:100*float((_z['ref'][_z['items'][:,2]==kd][:,_zc==p]>_z['rival'][_z['items'][:,2]==kd][:,_zc==p]).mean())
chk('E1: correct onset chosen by PhoWhisper, DPDFNet2 minus noisy',_zk(1,'dpdfnet2')-_zk(1,'noisy'),XI['E1'],.06); chk('E2: the same for the tone minus that for the onset',_zk(0,'dpdfnet2')-_zk(0,'noisy')-(_zk(1,'dpdfnet2')-_zk(1,'noisy')),XI['E2'],.06)
# part S (envelope against voice source, two parts of the gain): recount from the raw transcripts and from the decisions of the classifier, without code/iv_ana.py
XS={('zip', 'S1'): 1.97, ('zip', 'share'): 58.8, ('zip', 'broad'): 2.9, ('zip', 'fine'): 2.23, ('zip', 'xN'): 0.15, ('zip', 'xE'): -1.23, ('zip', 'S1G'): 3.43, ('zip', 'broadG'): 3.6, ('zip', 'fineG'): 0.93, ('zip', 'S1H'): 0.63, ('zip', 'broadH'): 2.32, ('zip', 'fineH'): 0.94, ('pho', 'S1'): 1.55, ('pho', 'share'): 36.7, ('pho', 'broad'): 4.85, ('pho', 'fine'): 4.09, ('pho', 'xN'): 0.41, ('pho', 'xE'): -2.27, ('pho', 'S1G'): 5.61, ('pho', 'broadG'): 6.78, ('pho', 'fineG'): 2.39, ('pho', 'S1H'): 0.52, ('pho', 'broadH'): 4.08, ('pho', 'fineH'): 1.74, ('large', 'S1'): 4.55, ('large', 'share'): 85.4, ('large', 'broad'): 5.94, ('large', 'fine'): 4.17, ('large', 'xN'): -0.1, ('large', 'xE'): -0.88, ('S2', 'E'): 8.3, ('tone share', 'E'): 96.7, ('S2', 'G'): 1.86, ('tone share', 'G'): 81.9, ('S2', 'H'): 6.97, ('tone share', 'H'): 96.6}
for a_,nm_ in(('zip','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3')):
    h_=_ih(f'cross_{a_}.jsonl.gz'); q_={p:_w(_in(h_,p)) for p in('N','E','xN','xE','gEB','gEF','vN','vE')}; chk(f'S1 {nm_}: enhanced minus noisy envelope, both with the clean source',q_['xE']-q_['xN'],XS[a_,'S1'],.06); chk(f'S {nm_}: share of the rise by the envelope alone',100*(q_['xE']-q_['xN'])/(q_['E']-q_['N']),XS[a_,'share'],.6); chk(f'S {nm_}: broad part of the gain alone minus noisy',q_['gEB']-q_['N'],XS[a_,'broad'],.06); chk(f'S {nm_}: fine part of the gain alone minus noisy',q_['gEF']-q_['N'],XS[a_,'fine'],.06); chk(f'S {nm_}: clean source on the noisy signal',q_['xN']-q_['N'],XS[a_,'xN'],.06); chk(f'S {nm_}: clean source on the enhanced signal',q_['xE']-q_['E'],XS[a_,'xE'],.06)
    if a_!='large': q_={p:_w(_in(h_,p)) for p in('N','G','H','xN','xG','xH','gGB','gGF','gHB','gHF')}; [chk(f'S {nm_}: {t_}, enhanced minus noisy envelope, both with the clean source',q_['x'+p]-q_['xN'],XS[a_,'S1'+p],.06) or chk(f'S {nm_}: {t_}, broad part alone minus noisy',q_[f'g{p}B']-q_['N'],XS[a_,'broad'+p],.06) or chk(f'S {nm_}: {t_}, fine part alone minus noisy',q_[f'g{p}F']-q_['N'],XS[a_,'fine'+p],.06) for p,t_ in(('G','GTCRN'),('H','HarmoChrono'))]
_z=np.load(_ir+'tone_cross.npz'); _zc=np.array([str(s_).split('_',2)[2] for s_ in _z['conds']])[_z['row'][:,1]]; _zt=lambda s_:100*float((_z['pred'][_zc==s_][:,2]==_z['row'][_zc==s_][:,3]).mean())
for p,(b_,f_) in {'E':('gEB','gEF'),'G':('gGB','gGF'),'H':('gHB','gHF')}.items(): chk(f'S2 {p}: tone accuracy, fine part alone minus broad part alone',_zt(f_)-_zt(b_),XS['S2',p],.06); chk(f'S {p}: share of the tone gain by the fine part alone',100*(_zt(f_)-_zt('N'))/(_zt(p)-_zt('N')),XS['tone share',p],.6)
# part T (moved onset boundaries; slow and fast part of the pitch contour): recount from the raw transcripts and from the decisions of the classifier, without code/iv_ana.py
XT={('zip', 'T1'): 1.21, ('zip', 'oS'): 1.23, ('zip', 'oM'): 1.18, ('zip', 'oL'): 0.99, ('zip', 'T2'): 18.84, ('zip', 'flat'): 21.52, ('zip', 'fast'): 2.62, ('zip', 'share'): 87.5, ('pho', 'T1'): 2.07, ('pho', 'oS'): 1.76, ('pho', 'oM'): 2.08, ('pho', 'oL'): 2.0, ('pho', 'T2'): 23.44, ('pho', 'flat'): 25.49, ('pho', 'fast'): 3.76, ('pho', 'share'): 92.0, ('A', 'pEC'): 79.67, ('A', 'pEF'): 32.35, ('A', 'pES'): 37.06, ('A', 'pED'): 74.87}
for a_,nm_ in(('zip','Zipformer'),('pho','PhoWhisper')):
    h_=_ih(f'robust_{a_}.jsonl.gz'); chk(f'T {nm_}: number of transcripts',len(h_),30500,0); q_={p:_w(_in(h_,p)) for p in('rEO','rEM','rES','rEL','rEOa','rEOb','rEOc','rEOd','pEC','pEF','pES','pED')}
    chk(f'T1 {nm_}: mean of the four moved onset stretches minus the middle of the rhyme',sum(q_['rEO'+c_] for c_ in 'abcd')/4-q_['rEM'],XT[a_,'T1'],.06)
    for c_,t_ in(('S','first'),('M','middle'),('L','last')): chk(f'T {nm_}: onset minus the {t_} part of the rhyme',q_['rEO']-q_['rE'+c_],XT[a_,'o'+c_],.06)
    chk(f'T2 {nm_}: only the slow part of the clean contour, minus the clean contour',q_['pES']-q_['pEC'],XT[a_,'T2'],.06); chk(f'T {nm_}: flat contour minus the clean contour',q_['pEF']-q_['pEC'],XT[a_,'flat'],.06); chk(f'T {nm_}: only the fast part, minus the clean contour',q_['pED']-q_['pEC'],XT[a_,'fast'],.06); chk(f'T {nm_}: share of the cost of a flat contour that is there without the fast part',100*(q_['pES']-q_['pEC'])/(q_['pEF']-q_['pEC']),XT[a_,'share'],.6)
_z=np.load(_ir+'tone_robust.npz'); _zc=np.array([str(s_).split('_',2)[2] for s_ in _z['conds']])[_z['row'][:,1]]; chk('T: order of the classifiers in the file',int([str(n_) for n_ in _z['names']]==['A','B','C']),1,0)
for p in('pEC','pEF','pES','pED'): chk(f'T: check of the manipulation, tone accuracy of classifier A on {p}',100*float((_z['pred'][_zc==p][:,0]==_z['row'][_zc==p][:,3]).mean()),XT['A',p],.06)
print('ALL OK' if not bad else f'{bad} MISMATCH'); sys.exit(bool(bad))
