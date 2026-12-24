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
print('ALL OK' if not bad else f'{bad} MISMATCH'); sys.exit(bool(bad))
