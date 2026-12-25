# counts the errors of the transcripts of docs/protocol_intervention.md with the word alignment of the main results (ali() in ana.py).
# usage: iv_counts.py <repo root> <set> [folder with the raw transcripts]      set: region | source | hc | cross | robust | sweep | level | vimd75 | vico
# reads <folder>/<set>_<recogniser>.jsonl.gz ({"k": "<sentence>|<noise>_<snr>_<signal>", "hyp": ...}); default folder results/intervention/raw. For vico the raw transcripts and the labels (vico_ref.json) stay outside the repository, only the counts are kept.
# writes results/intervention/counts_<set>.csv.gz: errors per clip, in total and by part of the syllable
import sys,os,re,json,gzip,glob; ROOT,SET=sys.argv[1:3]; RAW=sys.argv[3] if len(sys.argv)>3 else ROOT+'/results/intervention/raw'; sys.argv=['x',ROOT]
exec(open(sys.path[0]+'/ana.py').read().split('rows=[]')[0])          # sp() and ali(); the names T, W, L, K are taken by that file
from concurrent.futures import ProcessPoolExecutor
clean_=lambda h: re.sub(r'\s+',' ',re.sub(r'[^\w\s]',' ',u.normalize('NFC',str(h).lower()))).strip(); ONS=re.compile(r'^(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdđghklmnpqrstvx])?(.*)$')
def parts(b):
    o,r=ONS.match(b).groups(); k=re.search(r'(ng|nh|ch|[cmnpt])$',r); k=k.group(1) if k else ''; return {'k':'c','q':'c','qu':'c','gh':'g','ngh':'ng'}.get(o or '',o or ''),r[:len(r)-len(k)] if k else r,k
if SET in('region','source','hc','cross','robust','sweep','level'): REFS={str(i):clean_(t) for i,t in enumerate(pd.read_csv(ROOT+'/results/list_500.csv').txt)}
elif SET=='vimd75': q_=pd.read_csv(ROOT+'/results/replication/rep_list.csv',keep_default_na=False); REFS={k:clean_(t) for k,t in zip(q_.key,q_.text)}
else: REFS={k:clean_(t) for k,t in json.load(open(RAW+'/vico_ref.json',encoding='utf-8')).items()}
MEAS=['n','err','cap','ins','dele','sub','onset','vowel','coda','tone']
def one(a):
    r,h=a; o,ins=ali(r,clean_(h)); d=s_=on=vo=co=to=0
    for x,y in o:
        if y is None: d+=1
        elif x!=y: s_+=1; p,q=parts(x[0]),parts(y[0]); on+=p[0]!=q[0]; vo+=p[1]!=q[1]; co+=p[2]!=q[2]; to+=x[1]!=y[1]
    e=d+s_+ins; return len(o),e,min(e,len(o)),ins,d,s_,on,vo,co,to
if __name__=='__main__':
    out=[]
    for f in sorted(glob.glob(f'{RAW}/{SET}_*.jsonl.gz')):
        a=os.path.basename(f)[len(SET)+1:-9]; H=[json.loads(l) for l in gzip.open(f,'rt',encoding='utf-8')]; P=[(REFS[r['k'].split('|')[0]],r['hyp']) for r in H]; U=sorted(set(P))
        with ProcessPoolExecutor(4) as ex: M=dict(zip(U,ex.map(one,U,chunksize=200)))
        out+=[(a,*r['k'].split('|')[:1],*r['k'].split('|')[1].split('_',2),*M[p]) for r,p in zip(H,P)]; print(a,len(H),'clips |',len(U),'different transcripts',flush=True)
    d=pd.DataFrame(out,columns=['asr','key','noise','snr','arm']+MEAS); assert not d.duplicated(['asr','key','noise','snr','arm']).any(); d.sort_values(['asr','key','noise','snr','arm']).to_csv(f'{ROOT}/results/intervention/counts_{SET}.csv.gz',index=False,compression=dict(method='gzip',mtime=0)); print(SET,len(d),'rows')
