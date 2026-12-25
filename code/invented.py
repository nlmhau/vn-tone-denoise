# invented closing lines in the transcripts (exploratory): Whisper sometimes writes a line such as "Hãy subscribe cho kênh ..." or "Cảm ơn các bạn đã theo dõi" that nobody says in the clip.
# usage: invented.py <repo root> <folder with the raw ViCocktail transcripts>      writes results/intervention/invented.json: counts only, no transcripts (ViCocktail has no licence on its data card)
# "line": such a line is in the transcript and not in the reference. "speech replaced": in addition at least half of the words of the clip are wrong.
import sys,json,gzip,re,pandas as pd; ROOT,RAW=sys.argv[1:3]
PAT=re.compile(r'subscribe|ghiền mì gõ|đăng ký kênh|cảm ơn các bạn đã (theo dõi|xem|lắng nghe)|hẹn gặp lại|like và share|video hấp dẫn',re.I); O={'pattern':PAT.pattern,'ViCocktail':{},'main set, Whisper-large-v3':{}}
rd=lambda f:[json.loads(l) for l in (gzip.open(f,'rt',encoding='utf-8') if f.endswith('.gz') else open(f,encoding='utf-8'))]
ref=json.load(open(RAW+'/vico_ref.json',encoding='utf-8')); C=pd.read_csv(ROOT+'/results/intervention/counts_vico.csv.gz',dtype=dict(key=str)); E=C.set_index(['asr','key','arm'])[['err','n']].apply(tuple,axis=1).to_dict()
REPL=set()
for a in('zip','pho','large'):
    for r in rd(f'{RAW}/vico_{a}.jsonl.gz'):
        k,s=r['k'].split('|'); p=s.split('_')[2]; d=O['ViCocktail'].setdefault(a,{}).setdefault(p,{'clips':0,'line':0,'speech replaced':0}); hit=bool(PAT.search(r['hyp'])) and not PAT.search(ref[k]); e,n=E[(a,k,p)]; d['clips']+=1; d['line']+=hit; d['speech replaced']+=hit and 2*e>=n; REPL.update({k} if a=='large' and p=='dpdfnet2' and hit and 2*e>=n else ())
x=C[C.asr=='large'].pivot(index='key',columns='arm',values=['err','n']); d=x['err']['dpdfnet2']-x['err']['noisy']; big=d>=.5*x['n']['noisy']; O['ViCocktail, Whisper-large-v3, DPDFNet2 against unprocessed']={'clips that lose at least half of their words':int(big.sum()),'words lost in these clips, net':int(d[big].sum()),'words lost in the clips in which the speech is replaced, net':int(d[sorted(REPL)].sum()),'words lost in all clips, net':int(d.sum())}
REF={r['i']:r['ref'] for r in rd(ROOT+'/results/results_500.jsonl')}
for f in('whisper_large_v3_500.jsonl','harmochrono/whisper_large_v3_hc_500.jsonl'):
    for r in rd(f'{ROOT}/results/{f}'):
        i,s=r['k'].split('|'); p='_'.join(s.split('_')[2:])
        if 'harmo' in f and p=='noisy': continue
        d=O['main set, Whisper-large-v3'].setdefault(p,{'clips':0,'line':0}); d['clips']+=1; d['line']+=bool(PAT.search(r['hyp'])) and not PAT.search(REF[int(i)])
json.dump(O,open(ROOT+'/results/intervention/invented.json','w',encoding='utf-8'),ensure_ascii=False,indent=1); print(json.dumps(O,ensure_ascii=False,indent=0).replace('\n',' '))
