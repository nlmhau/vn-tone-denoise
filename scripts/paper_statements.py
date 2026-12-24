# The statements checked by check_paper.py: the expected sentence is rebuilt from the stored statistics.
c,ny=tone('C','clean')['acc'],tone('C','noisy')['acc']; g,d,h=(tone('C',p) for p in E3)
say('noise loss',f'from {n(c)}\\% to {n(ny)}\\%',f'từ {v(n(c))}\\% xuống {v(n(ny))}\\%')
say('tone gains',f'${s(g["diff"])}$ points with GTCRN (95\\% interval {n(g["lo"])} to {n(g["hi"])}), ${s(d["diff"])}$ with DPDFNet2 ({n(d["lo"])} to {n(d["hi"])}) and ${s(h["diff"])}$ with HarmoChrono ({n(h["lo"])} to {n(h["hi"])})',
  f'{v("$"+s(g["diff"])+"$")} điểm với GTCRN (khoảng tin cậy 95\\% từ {v(n(g["lo"]))} đến {v(n(g["hi"]))}), {v("$"+s(d["diff"])+"$")} với DPDFNet2 ({v(n(d["lo"]))} đến {v(n(d["hi"]))}) và {v("$"+s(h["diff"])+"$")} với HarmoChrono ({v(n(h["lo"]))} đến {v(n(h["hi"]))})')
w=[(D(a,p)['diff'],a,p) for a,p in pairs]; lo,hi=min(w),max(w); assert all(D(a,p)['lo']>0 for a,p in pairs) and all(tone('C',p)['lo']>0 for p in E3); assert lo[1:]==('zipformer','hc') and hi[1:]==('Whisper-large-v3','gtcrn')
say('range of the WER increase',f'from ${s(lo[0])}$ points (HarmoChrono, Zipformer) to ${s(hi[0])}$ points (GTCRN, Whisper-large-v3), and all nine intervals lie above zero',f'từ {v("$"+s(lo[0])+"$")} điểm (HarmoChrono, Zipformer) đến {v("$"+s(hi[0])+"$")} điểm (GTCRN, Whisper-large-v3), và cả chín khoảng tin cậy đều nằm trên 0')
b=[n(tone('B',p)['diff']) for p in E3]; say('variant B',f'gains {b[0]} points with GTCRN, {b[1]} with DPDFNet2 and {b[2]} with HarmoChrono',f'tăng {v(b[0])} điểm với GTCRN, {v(b[1])} với DPDFNet2 và {v(b[2])} với HarmoChrono')
o=[n(tone('C',p,'own')['diff']) for p in E3]; say('own boundaries',f'variant C gains {o[0]}, {o[1]} and {o[2]} points',f'biến thể C tăng {v(o[0])}; {v(o[1])} và {v(o[2])} điểm')
import collections; K=collections.defaultdict(collections.Counter)
for l in open(R+'/results/results_500.jsonl',encoding='utf-8'):
    r=json.loads(l)
    if r['noise']!='none': K[r['proc']].update(k=r['tone_k'],n=r['tone_n'])
v1={p:100*K[p]['k']/K[p]['n'] for p in('noisy','gtcrn','dpdfnet2')}; say('first classifier',f'({n(v1["noisy"])}\\% on noisy speech); it gained {n(v1["gtcrn"]-v1["noisy"])} points with GTCRN and {n(v1["dpdfnet2"]-v1["noisy"])} with DPDFNet2',f'(đúng {v(n(v1["noisy"]))}\\% trên tiếng nói có nhiễu); với bộ đó, mức tăng là {v(n(v1["gtcrn"]-v1["noisy"]))} điểm cho GTCRN và {v(n(v1["dpdfnet2"]-v1["noisy"]))} điểm cho DPDFNet2')
z=tone('C','gtcrn',sc='babble 0'); assert z['lo']<0<z['hi']; assert all(tone('C',p,sc=q)['lo']>0 for p in E3 for q in('babble 0','babble 5','env 0','env 5') if (p,q)!=('gtcrn','babble 0'))
say('the exception',f'(${s(z["diff"])}$, ${s(z["lo"])}$ to ${s(z["hi"])}$)',f'({v("$"+s(z["diff"])+"$")}; {v("$"+s(z["lo"])+"$")} đến {v("$"+s(z["hi"])+"$")})')
TN=('ngang','huyen','sac','hoi','nga','nang'); assert all(T[f'recall|C|{t}|{p}']['lo']>0 for t in TN for p in E3); q=[f'{T[f"recall|C|nga|{p}"]["recall"]:.0f}' for p in('clean','noisy','dpdfnet2')]; assert min(TN,key=lambda t:T[f'recall|C|{t}|noisy']['recall'])=='nga' and min(TN,key=lambda t:T[f'recall|C|{t}|clean']['n'])=='nga'; assert all(22<T[f'nga_as_hoi|C|{p}']<28 for p in('clean','noisy','dpdfnet2'))
say('recall of nga',f'its recall is {q[0]}\\% in clean speech, {q[1]}\\% in noise and {q[2]}\\% after DPDFNet2',f'tỷ lệ nhận ra là {q[0]}\\% trên giọng sạch, {q[1]}\\% khi có nhiễu và {q[2]}\\% sau DPDFNet2')
assert all(D(a,p,m)['lo']>0 for a,p in pairs for m in('dele','sub','onset','vowel','coda','tone')); t0=[A[a,'pooled',p,'toneonly']['value'] for a in('zipformer','PhoWhisper int8','PhoWhisper fp16','Whisper-large-v3') for p in('noisy',)+E3 if (a,'pooled',p,'toneonly') in A]; dt=max(abs(D(a,p,'toneonly')['diff']) for a,p in pairs)
say('only the tone wrong',f'{n(min(t0))} to {n(max(t0))} per 100 words, and enhancement changes their number by at most {n(dt,2)} per 100 words',f'từ {v(n(min(t0)))} đến {v(n(max(t0)))} trên 100 từ, và khử nhiễu chỉ làm con số này thay đổi không quá {v(n(dt,2))} trên 100 từ')
sg_=[D(a,p,'segonly')['diff']+D(a,p,'segtone')['diff'] for a,p in pairs]; sh=[D(a,p,'segtone')['diff']/x for (a,p),x in zip(pairs,sg_)]; assert .32<min(sh) and max(sh)<.68
say('segment errors',f'by {n(min(sg_))} to {n(max(sg_))} per 100 words',f'thêm từ {v(n(min(sg_)))} đến {v(n(max(sg_)))} trên 100 từ')
