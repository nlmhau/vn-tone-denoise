# make_kit.py <work folder> <out folder>: builds the listening test of docs/protocol_listening.md. Reads the clips of the main run (<work>/kg/audio/part*.npz) and the syllable intervals; writes
#   listening_test.html (the page with the sound inside; never goes into the repository), key.json (what each clip is and the correct answers; keep it away from the listeners) and items.csv (the chosen syllables, for the repository).
import sys,os,json,re,glob,io,wave,base64,zipfile,random,collections,csv,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/../code'); W,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
from tcommon import sp; from seglab import seg; import minpairs as mp, unicodedata as u, pandas as pd
RS=random.Random(2026); TONES=['ngang','huyền','sắc','hỏi','ngã','nặng']; MARK=dict(zip(TONES,['','\u0300','\u0301','\u0309','\u0303','\u0323']))
M=json.load(open(W+'/kg/score/meta.json',encoding='utf-8')); R=[json.loads(l) for l in open(HERE+'/../results/results_500.jsonl',encoding='utf-8')]; L=mp.lexicon([q['txt'] for q in csv.DictReader(open(W+'/t2/train.csv',encoding='utf-8')) if q['split']=='train'])   # attested syllables: the texts of the training set of the tone classifiers, as in part E of protocol_intervention.md
SPK={r['i']:(r['corpus'],r['spk']) for r in R}; EASY={r['i'] for r in R if r['proc']=='clean' and r['zip_e']==0 and r['pho_e']==0}                   # clean recordings that both recognisers transcribe without an error
D=pd.read_csv(HERE+'/../results/tone_v2/tone_v2_500_syllables.csv.gz'); D=D[(D.key=='none_99_clean')&(D['C both']==D.ref)]; RIGHT=set(zip(D.i,D.j))        # syllables whose tone the frozen classifier C gets right on the clean recording
SAME=[{'s','x'},{'ch','tr'},{'d','gi','r','v'},{'l','n'}]; grp=lambda a:next((i for i,g in enumerate(SAME) if a in g),a)                                  # onsets that merge in one of the large dialects never compete
def put(b,t):                                                      # the syllable b (written without tone mark) with tone t
    if t=='ngang': return b
    p=2 if b[:2]=='qu' or (b[:2]=='gi' and len(b)>2 and b[2] in 'aăâeêioôơuưy') else 0; V=[i for i in range(p,len(b)) if b[i] in 'aăâeêioôơuưy']; Q=[i for i in V if b[i] in 'ăâêôơư']
    k=Q[-1] if Q else V[0] if len(V)==1 else V[-1] if V[-1]<len(b)-1 else V[1] if len(V)==3 else V[0]; return u.normalize('NFC',b[:k+1]+MARK[t]+b[k+1:])
P={'tone':collections.defaultdict(list),'onset':collections.defaultdict(list)}
for i in range(500):
    w=M['txt'][i].split(); s=M['syl'].get(str(i)) or []
    if i not in EASY or len(w)!=len(s): continue
    C=mp.candidates(w,L)
    for j,(a,(t0,t1,t)) in enumerate(zip(w,s)):
        b,tt=sp(a); assert tt==t
        if C[j] is None or (i,j) not in RIGHT or not .12<=t1-t0<=.45 or j in(0,len(w)-1): continue
        o,v,k=seg(b); att={sp(x)[1] for x in C[j]['tone']}
        if k not in('p','t','c','ch') and len(att)>=3 and put(b,t)==a: P['tone'][t].append((i,j,t0,t1,a,[put(b,x) for x in TONES]))
        z={}
        for x in C[j]['onset']: z.setdefault(grp(seg(sp(x)[0])[0]),[]).append(x)
        z.pop(grp(o),None)
        if o and len(z)>=5: P['onset'][o].append((i,j,t0,t1,a,z))
print('possible tone targets',{t:len(P['tone'][t]) for t in TONES},'| possible onset targets',{o:len(v) for o,v in sorted(P['onset'].items(),key=lambda q:-len(q[1]))})
used=set(); nspk=collections.Counter(); X=[]                          # one target per sentence; speakers as even as possible
def take(pool,task,cls):
    q=[p for p in pool if p[0] not in used]; RS.shuffle(q); q.sort(key=lambda p:nspk[SPK[p[0]]] if SPK[p[0]][0]=='vivos' else 4)
    if not q: return False
    i,j,t0,t1,a,o=q[0]; used.add(i); nspk[SPK[i]]+=1
    if task=='onset': g=RS.sample(sorted(o),5) if all(isinstance(x,str) for x in o) else RS.sample(sorted(o,key=str),5); o=[RS.choice(o[x]) for x in g]+[a]; RS.shuffle(o)
    X.append(dict(task=task,cls=cls,i=i,j=j,t0=t0,t1=t1,word=a,opts=o)); return True
def fill(task,classes,per,tag):
    n0=len(X)
    for _ in range(per):
        for c in classes: assert take(P[task][c],task,c) or task=='onset',(task,c)
    for x in X[n0:]: x['use']=tag
ON=[o for o,v in P['onset'].items() if len(v)>=10]; ON.sort(key=lambda o:len(P['onset'][o]))
fill('tone',['ngã','hỏi','nặng','sắc','ngang','huyền'],12,'test'); fill('onset',ON,4,'test'); T=[x for x in X if x['task']=='onset']; drop=len(T)-72; assert drop>=0,len(T)
cnt=collections.Counter(x['cls'] for x in T)
for _ in range(drop): c=max(cnt,key=lambda o:(cnt[o],o)); k=[x for x in X if x['task']=='onset' and x['cls']==c][-1]; X.remove(k); cnt[c]-=1; used.discard(k['i'])
fill('tone',['hỏi','nặng','sắc','ngang','huyền'],1,'check'); fill('tone',['huyền'],1,'check'); fill('onset',RS.sample(ON,6),1,'check'); fill('tone',['sắc','nặng'],1,'practice'); fill('onset',RS.sample(ON,2),1,'practice')
# noise type and list: within every tone (and over the onsets in order) the four combinations of noise and version turn, so that both lists hold the same number of each
for task in('tone','onset'):
    g=[x for x in X if x['use']=='test' and x['task']==task]; g.sort(key=lambda x:x['cls'])
    for n,x in enumerate(g): x['noise']=('babble','env')[n%2]; x['first']=n//2%2       # first=0: list A hears the noisy version, list B the enhanced one; first=1: the other way round
files={}
for f in glob.glob(W+'/kg/audio/part*.npz'):
    for q in zipfile.ZipFile(f).namelist(): files.setdefault(int(q.split('|')[0]),f)
def clip(x,arm):
    a=np.load(files[x['i']])[f"{x['i']}|{arm}"]; a=a.astype('float64')/(32767 if a.dtype!=np.float32 else 1); s,e=max(0,int((x['t0']-.1)*16000)),min(len(a),int((x['t1']+.1)*16000)); y=a[s:e].copy(); n=160; y[:n]*=np.linspace(0,1,n); y[-n:]*=np.linspace(1,0,n)
    y*=10**(-23/20)/max(float(np.sqrt((y**2).mean())),1e-6); y*=min(1,.97/np.abs(y).max()); y=np.r_[np.zeros(1600),y,np.zeros(1600)]; b=io.BytesIO(); w=wave.open(b,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes((y*32767).astype('<i2').tobytes()); w.close(); return base64.b64encode(b.getvalue()).decode()
RS.shuffle(X); PAGE=[]; KEY=[]; SND={}
for n,x in enumerate(X):
    k=f'{n:03d}'; o=x['opts']; base=sp(x['word'])[0]; arms=['none_99_clean'] if x['use']!='test' else [f"{x['noise']}_0_{a}" for a in('noisy','dpdfnet2')]
    for v,a in enumerate(arms): SND[f'{k}{v}']=clip(x,a)
    PAGE.append(dict(k=k,task=x['task'],use=x['use'],o=o,**({'first':x['first']} if x['use']=='test' else {}),**({'c':o.index(x['word'])} if x['use']=='practice' else {}))); KEY.append(dict(k=k,task=x['task'],use=x['use'],sentence=x['i'],word=x['j'],syllable=x['word'],cls=x['cls'],options=o,correct=o.index(x['word']),noise=x.get('noise',''),first=x.get('first',''),versions=arms,corpus=SPK[x['i']][0],speaker=SPK[x['i']][1]))
h=open(HERE+'/page.html',encoding='utf-8').read(); assert h.count('/*ITEMS*/')==1; h=h.replace('/*ITEMS*/','const ITEMS='+json.dumps(PAGE,ensure_ascii=False)+';\nconst SND='+json.dumps(SND)+';'); open(OUT+'/listening_test.html','w',encoding='utf-8').write(h); json.dump(KEY,open(OUT+'/key.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
with open(OUT+'/items.csv','w',encoding='utf-8',newline='') as f: q=csv.writer(f); q.writerow('item task use sentence word syllable class options noise list_a_hears corpus speaker'.split()); [q.writerow([x['k'],x['task'],x['use'],x['sentence'],x['word'],x['syllable'],x['cls'],' '.join(x['options']),x['noise'],'' if x['first']=='' else ('noisy','enhanced')[x['first']],x['corpus'],x['speaker']]) for x in KEY]
t=[x for x in KEY if x['use']=='test']; print('test items',collections.Counter(x['task'] for x in t),'| per noise and version of list A',collections.Counter((x['task'],x['noise'],x['first']) for x in t)); print('tones',collections.Counter(x['cls'] for x in t if x['task']=='tone'),'| onsets',collections.Counter(x['cls'] for x in t if x['task']=='onset')); print('sentences',len({x['sentence'] for x in KEY}),'of',len(KEY),'items | speakers',len({x['speaker'] for x in t if x['corpus']=='vivos'}),'VIVOS,',sum(x['corpus']=='fleurs' for x in t),'items from FLEURS | page',os.path.getsize(OUT+'/listening_test.html')//2**20,'MB')
