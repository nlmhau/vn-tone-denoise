#!/usr/bin/env python3
# Independent check of the headline numbers: independent_check.py [repo root]      (about 15 seconds, standard library only)
# Reads the raw transcripts and the reference texts and computes the word error rates, the tone accuracy, their differences and the 95% intervals again.
# It shares no code with code/ana.py (alignment), code/resample.py (bootstrap), code/paper_asr.py or code/iv_ana.py: own text normalisation, own edit distance, own bootstrap.
# A stored value passes if the estimate agrees within 0.06 points and both ends of the interval within 0.35 points (the random draws differ). Prints "ALL OK".
import sys,os,re,json,gzip,csv,random,collections,unicodedata as ud
R=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__))); RES=R+'/results/'; TONE_MARKS='\u0300\u0301\u0303\u0309\u0323'; DRAWS=1500
def words(text):                                                   # lower case, no punctuation; the tone mark is taken off its letter, so that its place in the syllable does not matter
    out=[]
    for w in re.split(r'[^\w]+',ud.normalize('NFC',str(text)).lower()):
        if w: d=ud.normalize('NFD',w); out.append(''.join(c for c in d if c not in TONE_MARKS)+'|'+''.join(c for c in d if c in TONE_MARKS))
    return out
def distance(a,b):                                                 # edit distance between two lists of words
    p=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
        p=q
    return p[-1]
SENT=list(csv.DictReader(open(RES+'list_500.csv',encoding='utf-8'))); REF=[words(s['txt']) for s in SENT]; UNIT=[s['spk'] if s['corpus']=='vivos' else f'sentence {i}' for i,s in enumerate(SENT)]      # FLEURS does not name its speakers
SPK=sorted({u for u in UNIT if not u.startswith('sentence')}); ONE=sorted({u for u in UNIT if u.startswith('sentence')}); random.seed(20261225); DRAW=[random.choices(SPK,k=len(SPK))+random.choices(ONE,k=len(ONE)) for _ in range(DRAWS)]
MEMO={}
class Errors:                                                      # errors per unit and signal, four noise conditions together
    def __init__(s): s.e=collections.defaultdict(lambda:collections.defaultdict(int)); s.n=collections.defaultdict(lambda:collections.defaultdict(int)); s.clips=collections.Counter()
    def add(s,key,hyp,noise_only=None):
        i,c=key.split('|'); noise,snr,signal=c.split('_',2); i=int(i)
        if noise_only and noise!=noise_only: return
        k=(i,hyp)
        if k not in MEMO: MEMO[k]=distance(REF[i],words(hyp))
        s.e[signal][UNIT[i]]+=MEMO[k]; s.n[signal][UNIT[i]]+=len(REF[i]); s.clips[signal]+=1
    def wer(s,signal,units=None): e,n=s.e[signal],s.n[signal]; U=units or e; return 100*sum(e[u] for u in U)/sum(n[u] for u in U)
    def stat(s,f): v=sorted(f(lambda x,d=d:s.wer(x,d)) for d in DRAW); return f(s.wer),v[int(.025*DRAWS)],v[int(.975*DRAWS)]
def lines(path): return [json.loads(l) for l in (gzip.open(path,'rt',encoding='utf-8') if path.endswith('.gz') else open(path,encoding='utf-8')) if l.strip()]
bad=total=0
def compare(name,own,q,est='est',tol=(.06,.35)):
    global bad,total; ok=abs(own[0]-q[est])<=tol[0] and abs(own[1]-q['lo'])<=tol[1] and abs(own[2]-q['hi'])<=tol[1]; total+=1; bad+=not ok
    print(f"{'ok  ' if ok else 'DIFF'} {name:78s} {own[0]:+7.2f} [{own[1]:+7.2f}, {own[2]:+7.2f}]   stored {q[est]:+7.2f} [{q['lo']:+7.2f}, {q['hi']:+7.2f}]")
less=lambda a,b:lambda w:w(a)-w(b); share=lambda a,b,c,d:lambda w:100*(w(a)-w(b))/(w(c)-w(d))

print('== main run (Fig. 1, H2, H3)'); M={a:Errors() for a in('zipformer','PhoWhisper fp16','Whisper-large-v3')}; H=RES+'harmochrono/'
T={a:{} for a in M}
for r in lines(RES+'results_500.jsonl'): T['zipformer'][f"{r['i']}|{r['noise']}_{r['snr']}_{r['proc']}"]=r['hyp']
for a,fs in(('zipformer',(H+'zipformer_hc_500.jsonl',)),('PhoWhisper fp16',(RES+'mechanism/mech_pho_fp16.jsonl',H+'pho_fp16_500.jsonl')),('Whisper-large-v3',(RES+'whisper_large_v3_500.jsonl',))):
    for f in fs: T[a].update({r['k']:r['hyp'] for r in lines(f)})
T['Whisper-large-v3'].update({r['k']:r['hyp'] for r in lines(H+'whisper_large_v3_hc_500.jsonl') if r['k'].split('_')[-1] in('hc','mix50hc')})
STORED={(r['asr'],r['proc']):r for r in json.load(open(RES+'paper/asr_stats.json')) if r['scope']=='pooled' and r['measure']=='err'}
for a in M:
    for k,h in T[a].items():
        if not k.split('|')[1].startswith('none'): M[a].add(k,h)
    for p in('gtcrn','dpdfnet2','hc','mix50','mix50hc'): assert M[a].clips[p]==M[a].clips['noisy']==2000,(a,p,M[a].clips[p]); compare(f'{a}: {p} - noisy',M[a].stat(less(p,'noisy')),STORED[a,p],'diff')

print('== tone accuracy (H1): decisions of classifier C against the tones of the spelling'); TONE={'':0,'\u0300':1,'\u0301':2,'\u0309':3,'\u0303':4,'\u0323':5}; K=Errors(); stored_tones=collections.defaultdict(dict)
for f in(RES+'tone_v2/tone_v2_own_syllables.csv.gz',H+'hc_tone_syllables.csv.gz'):
    for r in csv.DictReader(gzip.open(f,'rt')):
        i,p,t=int(r['i']),r['cond'].split('_',2)[2],int(r['ref']); assert stored_tones[i].setdefault(int(r['j']),t)==t
        if not r['cond'].startswith('none'): K.e[p][UNIT[i]]+=int(r['C_clean'])==t; K.n[p][UNIT[i]]+=1
same=part=0                                                        # the stored tones must follow from the spelling: the same list, or the list without foreign words (which carry no tone and are not scored)
for i,d in stored_tones.items(): a=[TONE[w.split('|')[1]] for w in REF[i]]; b=[d[j] for j in sorted(d)]; rest=iter(a); same+=a==b; part+=a!=b and all(x in rest for x in b)
print(f'     stored tones equal to the spelling in {same} sentences, equal after leaving out foreign words in {part}, different in {len(stored_tones)-same-part}'); bad+=len(stored_tones)-same-part; TS=json.load(open(RES+'paper/tone_stats.json'))
for p in('gtcrn','dpdfnet2','hc','mix50','mix50hc'): compare(f'tone accuracy C: {p} - noisy',K.stat(less(p,'noisy')),TS['C|clean|pooled|'+p],'diff')

print('== interviews (ViMD) with added noise: the replication of H1, H2 and H3'); RP=RES+'replication/'; LIST=[r for r in csv.DictReader(open(RP+'rep_list.csv',encoding='utf-8')) if r['part']=='R']; RREF={r['key']:words(r['text']) for r in LIST}; RS=json.load(open(RP+'rep_stats.json')); KEYS=sorted(RREF); RDRAW=[random.choices(KEYS,k=len(KEYS)) for _ in range(DRAWS)]
class Rec(Errors):                                                 # one recording per speaker, so the recording is the unit
    def stat(s,f): v=sorted(f(lambda x,d=d:s.wer(x,d)) for d in RDRAW); return f(s.wer),v[int(.025*DRAWS)],v[int(.975*DRAWS)]
for a,f,nm in(('Zipformer','rep_zip.jsonl','Zipformer'),('PhoWhisper','rep_pho_fp16.jsonl','PhoWhisper')):
    E=Rec()
    for r in lines(RP+f):
        k,c=r['k'].split('|')
        if k in RREF and not c.startswith('none'): p=c.split('_',2)[2]; E.e[p][k]+=distance(RREF[k],words(r['hyp'])); E.n[p][k]+=len(RREF[k])
    for p in('gtcrn','dpdfnet2','mix50'): compare(f'ViMD, {a}: {p} - noisy',E.stat(less(p,'noisy')),RS[f'R|wer|{nm}|err|all|pooled|{p}'],'diff')
E=Rec()
for r in csv.DictReader(gzip.open(RP+'rep_tone_syllables.csv.gz','rt')):
    if r['key'] in RREF and not r['cond'].startswith('none'): p=r['cond'].split('_',2)[2]; E.e[p][r['key']]+=r['C']==r['ref']; E.n[p][r['key']]+=1
for p in('gtcrn','dpdfnet2','mix50'): compare(f'ViMD, tone accuracy C: {p} - noisy',E.stat(less(p,'noisy')),RS['R|tone|C|acc|all|pooled|'+p],'diff')

IV=json.load(open(RES+'intervention/iv_stats.json')); NAME=dict(zip='Zipformer',pho='PhoWhisper',large='Whisper-large-v3'); RAW=RES+'intervention/raw/'
def load(part,a,noise=None):
    E=Errors(); [E.add(r['k'],r['hyp'],noise) for r in lines(f'{RAW}{part}_{a}.jsonl.gz')]; return E
print('== parts A and B: onsets, rhymes, pitch, voice source, envelope (DPDFNet2)')
for a in NAME:
    E=load('region',a); compare(f'A1 {NAME[a]}: only the onsets enhanced - noisy',E.stat(less('rEO','N')),IV[f'A|{a}|A1 enhanced onsets - noisy']); compare(f'A2 {NAME[a]}: onsets - equally long part of the rhymes',E.stat(less('rEO','rEM')),IV[f'A|{a}|A2 enhanced onsets - enhanced M'])
    E=load('source',a); compare(f'B1 {NAME[a]}: flat - own pitch, enhanced',E.stat(less('pEF','pEE')),IV[f'B|{a}|B1 flat - own pitch, enhanced']); compare(f'B2 {NAME[a]}: enhanced - noisy, both with the clean pitch',E.stat(less('pEC','pNC')),IV[f'B|{a}|B2 enhanced - noisy, both with the clean pitch'])
    compare(f'B2 {NAME[a]}: share of the rise that remains, %',E.stat(share('pEC','pNC','pEE','pNN')),IV[f'B|{a}|rise that remains with the clean pitch in %'],tol=(1,8)); compare(f'B3 {NAME[a]}: clean source - clean envelope',E.stat(less('wCE','wEC')),IV[f'B|{a}|B3 clean source - clean envelope'])
    for x,s in(('wCE','clean source alone in %'),('wEC','clean envelope alone in %')): compare(f'B3 {NAME[a]}: gap closed by the {s}',E.stat(lambda w,x=x:100*(w('wEE')-w(x))/(w('wEE')-w('wCC'))),IV[f'B|{a}|{s}'],tol=(.2,1.2))
if os.path.exists(RAW+'cross_zip.jsonl.gz'):
    print('== part S: envelope with the same clean source, and the two parts of the gain (DPDFNet2)')
    for a in NAME:
        E=load('cross',a); P=f'S|{a}|'
        for t,x,y in(('S1 enhanced - noisy envelope, both with the clean source','xE','xN'),('enhanced - noisy','E','N'),('broad part alone - noisy','gEB','N'),('fine part alone - noisy','gEF','N')): compare(f'{NAME[a]}: {t}',E.stat(less(x,y)),IV[P+t])
        compare(f'{NAME[a]}: share of the rise by the envelope alone, %',E.stat(share('xE','xN','E','N')),IV[P+'share of the rise by the envelope alone in %'],tol=(1,6))
        for z in('babble','env'): E=load('cross',a,z); compare(f'{NAME[a]}, {z}: enhanced - noisy envelope, both with the clean source',E.stat(less('xE','xN')),IV[f'{P}{z}|enhanced - noisy envelope, both with the clean source'])
print(f'{total} values compared,',f'{bad} differ' if bad else 'ALL OK'); sys.exit(bool(bad))
