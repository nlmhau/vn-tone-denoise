# Part T4 of docs/protocol_intervention.md: keep the score of every rival of the minimal pairs of part E, not only of the best one, with what a fair comparison needs.
# usage: python -I pairs_all.py <work dir> <repo root>      needs <work dir>/kg/out_asr/asr_small.zip (output of the notebook of part E), <work dir>/t2/train.csv (training transcripts) and the tokenizer of PhoWhisper-small in <work dir>/models/phow
#   -> results/intervention/pairs_all.npz: cand (sentence, word, kind 0 tone 1 onset, candidate; -1 = the correct syllable), scores (log-probability with every signal; the spellings of a syllable are added up as in part E),
#      tokens (number of tokens of the spelling in the lexicon or in the reference), freq (how often the syllable occurs in the training transcripts, all spellings), signals
# The downloaded archive is data only: arrays are read with allow_pickle=False, nothing in it is run.
import sys,os,io,csv,re,zipfile,collections,unicodedata as u,numpy as np
WK,RT=sys.argv[1:3]; sys.path.insert(0,RT+'/code'); import minpairs as mp; from tcommon import sp; from seglab import seg
from transformers import WhisperTokenizer
clean=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip()
rows=lambda f:list(csv.DictReader(open(f,encoding='utf-8')))
train=[r['txt'] for r in rows(WK+'/t2/train.csv') if r['split']=='train']; test=[r['txt'] for r in rows(RT+'/results/list_500.csv')]; assert len(test)==500
LEX=mp.lexicon(train); N=collections.Counter(seg(sp(w)[0])+(sp(w)[1],) for t in train for w in t.split() if mp.well_formed(w)); TK=WhisperTokenizer.from_pretrained(WK+'/models/phow'); ntok=lambda j,w:len(TK(w if j==0 else ' '+w,add_special_tokens=False).input_ids)
z=zipfile.ZipFile(WK+'/kg/out_asr/asr_small.zip'); A=[np.load(io.BytesIO(z.read(n)),allow_pickle=False) for n in sorted(z.namelist()) if n.startswith('pairs_')]; R=np.concatenate([a['rows'] for a in A]).astype(int); S=np.concatenate([a['scores'] for a in A]).astype('float64'); SIG=A[0]['signals']; assert all((a['signals']==SIG).all() for a in A)
out=[];sc=[];tk=[];fr=[]; k=0; same=0
for i in sorted(set(R[:,0])):                                       # the rows of a sentence are rebuilt in the order of Scorer.layout() and must agree with the stored ones
    words=clean(test[i]).split(); C=mp.candidates(words,LEX)
    for j,c in enumerate(C):
        if c is None: continue
        for kd,kind in enumerate(('tone','onset')):
            if not c[kind]: continue
            for n,w in enumerate([words[j]]+c[kind]):
                F=mp.forms(w); q=np.arange(k,k+len(F)); assert (R[q]==[[i,j,kd,n-1,f] for f in range(len(F))]).all(),(i,j,kind,n); k+=len(F)
                b,t=sp(w); out.append((i,j,kd,n-1)); sc.append(np.logaddexp.reduce(S[q],0)); tk.append(ntok(j,w)); fr.append(N[seg(b)+(t,)]); same+=len({ntok(j,x) for x in F})==1
assert k==len(R),(k,len(R)); out=np.array(out,'int16'); tk=np.array(tk,'int8'); fr=np.array(fr,'int32')
np.savez_compressed(RT+'/results/intervention/pairs_all.npz',cand=out,scores=np.array(sc,'float32'),tokens=tk,freq=fr,signals=SIG)
ref=out[:,3]<0; print('rows',len(R),'| candidates',len(out),'| correct syllables',int(ref.sum()),'| rivals: tone',int(((out[:,2]==0)&~ref).sum()),'onset',int(((out[:,2]==1)&~ref).sum()),'| sentences',len(set(out[:,0])))
print('all spellings of a candidate have the same number of tokens:',same,'of',len(out),'| tokens per candidate: tone rivals %.2f, onset rivals %.2f, correct %.2f'%(tk[(out[:,2]==0)&~ref].mean(),tk[(out[:,2]==1)&~ref].mean(),tk[ref].mean()),'| lexicon',len(LEX),'syllables from',len(train),'transcripts')
