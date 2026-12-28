# LaTeX tables of the paper, written from the stored result files (no number is typed by hand). usage: paper_tables.py <repo root> <out folder> en|vi [extra] (with "extra" also tab_tones, tab_probes and tab_joint, which the paper no longer prints)
import sys,json,os,pandas as pd; ROOT,OUT,LG=sys.argv[1:4]; os.makedirs(OUT,exist_ok=True); L=lambda e,v:e if LG=='en' else v
A=pd.DataFrame(json.load(open(ROOT+'/results/paper/asr_stats.json'))); T=json.load(open(ROOT+'/results/paper/tone_stats.json')); R=[json.loads(l) for l in open(ROOT+'/results/results_500.jsonl',encoding='utf-8')]
q=pd.DataFrame([dict(noise=r['noise'],snr=r['snr'],proc=r['proc'],stoi=r.get('stoi'),pesq=r.get('pesq')) for r in R if r['proc']!='clean']); Q=q.groupby(['noise','snr','proc'])[['stoi','pesq']].mean(); MS=ROOT+'/results/mechanism/mech_stats.json'; M=json.load(open(MS)) if os.path.exists(MS) else None
wer=lambda a,sc,p:float(A[(A.asr==a)&(A.scope==sc)&(A.proc==p)&(A.measure=='err')].value.iloc[0]); dec=lambda x,n=1:(f'{x:.{n}f}' if LG=='en' else f'{x:.{n}f}'.replace('.',',')); sg=lambda x,n=1:('$+$' if x>=0 else '$-$')+dec(abs(x),n)
IVF=ROOT+'/results/intervention/iv_stats.json'; IV=json.load(open(IVF)) if os.path.exists(IVF) else {}
def write(n,s): open(f'{OUT}/{n}_{LG}.tex','w',encoding='utf-8').write('% written by code/paper_tables.py, do not edit\n'+s)
def cleanwer():
    d=pd.read_csv(ROOT+'/results/paper/asr_clips.csv.gz'); c=d[d.proc=='clean'].groupby('asr')[['err','n']].sum(); return (100*c.err/c.n).to_dict()
def main():
    N=dict(noisy=L('Noisy','Có nhiễu'),gtcrn='GTCRN',dpdfnet2='DPDFNet2',hc='HarmoChrono',mix50=L('50\\% mix','Trộn 50\\%')); C=cleanwer(); s=['\\begin{tabular}{@{}l@{\\hspace{4pt}}l@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{\\hspace{6pt}}c@{\\hspace{7pt}}c@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{}}\\toprule',L(' & & & & Tone & \\multicolumn{3}{c}{WER $\\downarrow$}\\\\ \\cmidrule(l){6-8}\nNoise & Signal & STOI & PESQ & acc.\\,$\\uparrow$ & Zipf. & PhoW. & Whis.\\\\ \\midrule',' & & & & Thanh & \\multicolumn{3}{c}{WER $\\downarrow$}\\\\ \\cmidrule(l){6-8}\nNhiễu & Tín hiệu & STOI & PESQ & điệu\\,$\\uparrow$ & Zipf. & PhoW. & Whis.\\\\ \\midrule')]
    s.append(f"{L('None','Không')} & {L('Clean','Sạch')} & -- & -- & {dec(T['C|clean|pooled|clean']['acc'])} & {dec(C['zipformer'])} & {dec(C['PhoWhisper fp16'])} & {dec(C['Whisper-large-v3'])}\\\\")
    for nz,sn in(('babble',0),('babble',5),('env',0),('env',5)):
        s.append('\\midrule'); sc=f'{nz} {sn}'; row=[]; P=list(N)
        for k,p in enumerate(P):
            if p=='hc': u=(M or {}).get('quality',{}).get(f'{nz}_{sn}_hc'); st=(u['stoi'],u['pesq']) if u else None
            else: st=tuple(Q.loc[(nz,sn,p)])
            v=[T[f'C|clean|{sc}|{p}']['acc'],wer('zipformer',sc,p),wer('PhoWhisper fp16',sc,p),wer('Whisper-large-v3',sc,p)]; row.append((p,st,v))
        best=[max(r[2][0] for r in row)]+[min(round(r[2][j],1) for r in row) for j in(1,2,3)]
        for k,(p,st,v) in enumerate(row):
            b=lambda j:('\\textbf{%s}'%dec(v[j]) if round(v[j],1)==round(best[j],1) else dec(v[j])); nm={0:L(f'Babble',f'Nhiều'),1:L(f'{sn}\\,dB','người nói') if nz=='babble' else f'{sn}\\,dB',2:f'{sn}\\,dB' if LG!='en' and nz=='babble' else ''}
            lab=(nm.get(k,'') if nz=='babble' else {0:L('Environm.','Môi trường'),1:f'{sn}\\,dB'}.get(k,'')); s.append(f"{lab} & {N[p]} & {dec(st[0],2) if st else '@@'} & {dec(st[1],2) if st else '@@'} & {b(0)} & {b(1)} & {b(2)} & {b(3)}\\\\")
    s.append('\\bottomrule\\end{tabular}'); write('tab_main','\n'.join(s)+'\n')
def controls():
    # change caused by each enhancer for tone and segment classifiers, trained without (natural) and with (multi) enhanced speech; boundaries from clean speech; values whose 95% interval includes zero are in parentheses
    E=('gtcrn','dpdfnet2','hc'); G=M['acc']; nm=dict(tone=L('Tone','Thanh'),onset=L('Onset','Âm đầu'),vowel=L('Vowel','Nguyên âm'),coda=L('Coda','Âm cuối'))
    s=['\\begin{tabular}{@{}l@{\\hspace{3pt}}l@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{\\hspace{4pt}}c@{\\hspace{4pt}}c@{\\hspace{6pt}}c@{\\hspace{5pt}}c@{\\hspace{4pt}}c@{\\hspace{4pt}}c@{}}\\toprule',L(' & & \\multicolumn{4}{c}{Natural training} & \\multicolumn{4}{c}{Multi training}\\\\ \\cmidrule(r{6pt}){3-6}\\cmidrule{7-10}\nTarget & & Noisy & GT & DP & HC & Noisy & GT & DP & HC\\\\ \\midrule',' & & \\multicolumn{4}{c}{Huấn luyện tự nhiên} & \\multicolumn{4}{c}{Huấn luyện đa điều kiện}\\\\ \\cmidrule(r{6pt}){3-6}\\cmidrule{7-10}\nĐích & & Nhiễu & GT & DP & HC & Nhiễu & GT & DP & HC\\\\ \\midrule')]
    def cell(n,p): r=G[f'{n}|clean|{p}']; t=sg(r['diff']); return t if r['ci'][0]>0 or r['ci'][1]<0 else f'({t})'
    for t,v in (('tone','C'),('tone','A'),('tone','B'),('onset','B'),('vowel','B'),('coda','B')):
        if (t,v)==('onset','B'): s.append('\\midrule')
        r=[]
        for reg in('nat','multi'): n=f'tone_{v}_frozen' if (t,reg)==('tone','multi') else f'{t}_{v}_{reg}'; r+=[dec(G[f'{n}|clean|noisy']['acc'])]+[cell(n,p) for p in E]
        s.append(f'{nm[t]} & {v} & '+' & '.join(r)+'\\\\')
        if (t,v)==('tone','C') and IV and 'D|accuracy|tone_C_nat_unseen|noisy' in IV:     # the same classifier trained with noise that shares nothing with the test noise (mean of three runs)
            c3=lambda q:sg(q['est']) if q['lo']>0 or q['hi']<0 else f"({sg(q['est'])})"; r=[]
            for reg in('nat','multi'): r+=[dec(IV[f'D|accuracy|tone_C_{reg}_unseen|noisy'])]+[c3(IV[f'D|tone_C_{reg}, unseen noise, {p} - noisy']) for p in E]
            s.append(L('{\\scriptsize\\,unseen noise}','{\\scriptsize nhiễu chưa gặp}')+' & C & '+' & '.join(r)+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_controls','\n'.join(s)+'\n')
def tones():
    # recall of each tone (exploratory), frozen classifier C, boundaries from clean speech, four noise conditions pooled
    v=(lambda x:'\\vi{%s}'%x) if LG=='en' else (lambda x:'\\emph{%s}'%x); NM=[('ngang','ngang','ma'),('huyen','huyền','mà'),('sac','sắc','má'),('hoi','hỏi','mả'),('nga','ngã','mã'),('nang','nặng','mạ')]; r=lambda t,p:T[f'recall|C|{t}|{p}']; N=sum(r(t,'clean')['n'] for t,_,_ in NM)
    s=['\\begin{tabular}{@{}l@{\\hspace{4pt}}l@{\\hspace{8pt}}c@{\\hspace{8pt}}c@{\\hspace{6pt}}c@{\\hspace{8pt}}c@{\\hspace{6pt}}c@{\\hspace{6pt}}c@{}}\\toprule',L('Tone & & Share & Clean & Noisy & GT & DP & HC\\\\ \\midrule','Thanh & & Tỷ lệ & Sạch & Nhiễu & GT & DP & HC\\\\ \\midrule')]
    for t,nm,ex in NM: assert all(r(t,p)['lo']>0 for p in('gtcrn','dpdfnet2','hc')); s.append(f"{v(nm)} & {v(ex)} & {dec(100*r(t,'clean')['n']/N)} & {dec(r(t,'clean')['recall'])} & {dec(r(t,'noisy')['recall'])} & "+' & '.join(sg(r(t,p)['diff']) for p in('gtcrn','dpdfnet2','hc'))+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_tones','\n'.join(s)+'\n')
def probes():
    # linear probes on the final encoder output of each recogniser, trained on clean and noisy clips (test M4): accuracy on noisy speech and change after DPDFNet2; a value whose 95% interval includes zero is in parentheses
    E=json.load(open(ES)); nm=dict(tone=L('Tone','Thanh'),onset=L('Onset','Âm đầu'),vowel=L('Vowel','Nguyên âm'),coda=L('Coda','Âm cuối')); s=['\\begin{tabular}{@{}l'+L('@{\\hspace{7pt}}c@{\\hspace{4pt}}c','@{\\hspace{6.5pt}}c@{\\hspace{4pt}}c')*4+'@{}}\\toprule',' & '+' & '.join(f'\\multicolumn{{2}}{{c}}{{{n}}}' for n in nm.values())+'\\\\ '+''.join(f'\\cmidrule(lr){{{2*k+2}-{2*k+3}}}' for k in range(4)),L('Encoder','Bộ mã hóa')+' & '+' & '.join([L('Noisy','Nhiễu')+' & DP']*4)+'\\\\ \\midrule']
    for m,mn in(('zip','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3')):
        r=[E[f"{m}|{E['last'][m]}|nat|{t}"] for t in nm]; c=lambda x:sg(x['diff']) if x['ci'][0]>0 or x['ci'][1]<0 else f"({sg(x['diff'])})"; s.append(mn+' & '+' & '.join(f"{dec(x['noisy']['acc'])} & {c(x['dpdfnet2'])}" for x in r)+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_probes','\n'.join(s)+'\n')
def joint():
    # PhoWhisper-small as released and after tuning (amendments 3 to 10): WER by input, four noise conditions pooled, mean of the training runs. 'Both' = noisy and enhanced signal together: the 50% mix, the gate output for (v), two streams for (vi) and (vii). 'Noisy' of (vi) and (vii) = the noisy signal in both streams. Without long_stats.json only the block for 1,000 updates is written
    J=json.load(open(JS)); c=lambda k,p:dec(J[k]['wer'][p]) if k in J and p in J[k]['wer'] else '--'; e4='@{\\hspace{'+L('4.5','3.5')+'pt}}'; h=L('Clean & Noisy & DP & Both','Sạch & Nhiễu & DP & Cả hai')
    H=[(up,D) for up,D in((1000,json.load(open(TS))['wer'] if os.path.exists(TS) else {}),(4000,json.load(open(LS))['wer']['4000'] if os.path.exists(LS) else {})) if D]; two=len(H)>1
    s=['\\begin{tabular}{@{}l'+f'{e4}c'*4+('@{\\hspace{10pt}}c'+f'{e4}c'*3 if two else '')+'@{}}\\toprule',f'PhoWhisper & {h}'+f' & {h}'*two+'\\\\ \\midrule',L('As released','Bản phát hành')+' & '+' & '.join(c('PhoWhisper fp16',p) for p in('clean','noisy','dpdfnet2','mix50'))+' & & & & '*two+'\\\\ \\midrule']
    s.append(L('Tuned with','Tinh chỉnh với')+''.join(' & \\multicolumn{4}{c}{\\emph{'+L(f'{up:,} updates',f'{up:,} bước'.replace(',','.'))+'}}' for up,_ in H)+'\\\\')
    for g,lab in(('ftn',L('(iii) clean, noisy','(iii) sạch, có nhiễu')),('fte',L('(iv) clean, noisy, DP','(iv) sạch, có nhiễu, DP')),('jfull',L('(v) gate','(v) cổng trộn')),('dual',L('(vi) early fusion','(vi) hợp nhất sớm')),('late',L('(vii) late fusion','(vii) hợp nhất muộn')),('ftm',L('(viii) clean, 50\\% mix','(viii) sạch, trộn 50\\%'))):
        if g!='jfull' and not any(g in D for _,D in H): continue
        v=lambda D,p:dec(D[g][p]['mean']) if g in D and p in D[g] else '--'
        s.append(lab+' & '+' & '.join([c('own jfull',p) for p in('clean','noisy','dpdfnet2','jfull')]+['--']*4*two if g=='jfull' else [v(D,p) for up,D in H for p in('clean','noisy' if g[0]=='f' else 'nn','dpdfnet2','mix50' if g[0]=='f' else 'pair')])+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_joint','\n'.join(s)+'\n')
def rep():
    # replication (docs/protocol_replication.md): change against the noisy signal (ViMD with added noise, all recordings and by region label) or against the unprocessed recording (low estimated SNR, nothing added); tone = frozen classifier C; a value whose 95% interval includes zero is in parentheses
    J=json.load(open(RS)); z=lambda x:dec(0.) if round(x,1)==0 else sg(x); c=lambda r:z(r['diff']) if r['lo']>0 or r['hi']<0 else f"({z(r['diff'])})"; n=J['list']; two=[a for a in('Zipformer','PhoWhisper') if a in J['recognisers']]
    s=['\\begin{tabular}{@{}l@{\\hspace{5pt}}c@{\\hspace{4pt}}c@{\\hspace{8pt}}c@{\\hspace{4pt}}c@{\\hspace{4pt}}c@{\\hspace{8pt}}c@{\\hspace{4pt}}c@{\\hspace{4pt}}c@{}}\\toprule',L(' & \\multicolumn{2}{c}{Tone (C)} & \\multicolumn{3}{c}{WER, Zipformer} & \\multicolumn{3}{c}{WER, PhoWhisper}','& \\multicolumn{2}{c}{Thanh (C)} & \\multicolumn{3}{c}{WER, Zipformer} & \\multicolumn{3}{c}{WER, PhoWhisper}')+'\\\\ \\cmidrule(r{6pt}){2-3}\\cmidrule(r{6pt}){4-6}\\cmidrule{7-9}',L('Recordings','Bản ghi')+' & GT & DP & GT & DP & 50\\% & GT & DP & 50\\%\\\\ \\midrule']
    row=lambda lab,t,w: lab+' & '+' & '.join([c(J[t%p]) for p in('gtcrn','dpdfnet2')]+[c(J[w%(a,p)]) if a in two else '@@' for a in('Zipformer','PhoWhisper') for p in('gtcrn','dpdfnet2','mix50')])+'\\\\'
    for sc,lab in(('all',L('ViMD, all','ViMD, tất cả')),('North',L('\\quad North','\\quad Bắc')),('Central',L('\\quad Central','\\quad Trung')),('South',L('\\quad South','\\quad Nam'))): s.append(row(lab,f'R|tone|C|acc|{sc}|pooled|%s',f'R|wer|%s|err|{sc}|pooled|%s'))
    s.append('\\midrule')
    for src,lab in(('NV','ViMD$^{\\dagger}$'),('NF','FLEURS$^{\\dagger}$')): s.append(row(lab,f'{src}|tone|C|acc|%s',f'{src}|wer|%s|err|%s'))
    if IV and 'V|tone C|all|gtcrn - unprocessed' in IV:                    # ViCocktail, unit of the bootstrap: the video (docs/protocol_intervention.md, part V)
        q_=lambda k:c(dict(diff=IV[k]['est'],lo=IV[k]['lo'],hi=IV[k]['hi'])); vk={'dpdfnet2':'V1 dpdfnet2'}; s.append('ViCocktail$^{\\dagger}$ & '+' & '.join([q_(f'V|tone C|all|{p} - unprocessed') for p in('gtcrn','dpdfnet2')]+[q_(f'V|{a}|all|{vk.get(p,p)} - unprocessed') for a in('zip','pho') for p in('gtcrn','dpdfnet2','mix50')])+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_rep','\n'.join(s)+'\n')
def overview():
    # every group of experiments of the paper on one page: question, comparison, status of the main test, answer. The two ranges and the two gains of the mix are computed; the rest is in words
    g=[T[f'C|clean|pooled|{p}']['diff'] for p in('gtcrn','dpdfnet2','hc')]; q=A[(A.scope=='pooled')&(A.measure=='err')]; d=lambda a,p:float(q[(q.asr==a)&(q.proc==p)]['diff'].iloc[0]); w=[d(a,p) for a in('zipformer','PhoWhisper fp16','Whisper-large-v3') for p in('gtcrn','dpdfnet2','hc')]; m=[d(a,'mix50') for a in('zipformer','PhoWhisper fp16')]; rg=L('registered','chốt trước'); ex=L('exploratory','thăm dò')
    S=[('sec:first',L('Does enhancement change tone and words?','Khử nhiễu làm thanh và từ thay đổi ra sao?'),L('enhanced against noisy signal: 3 enhancers, tone classifier, 3 recognisers','tín hiệu đã khử nhiễu so với tín hiệu có nhiễu: 3 mô hình khử nhiễu, bộ phân loại thanh, 3 hệ nhận dạng'),rg,L(f'tone accuracy {sg(min(g))} to {sg(max(g))} points, WER {sg(min(w))} to {sg(max(w))}',f'độ đúng thanh {sg(min(g))} đến {sg(max(g))} điểm, WER {sg(min(w))} đến {sg(max(w))} điểm')),
     ('sec:first',L('Which errors are added?','Lỗi tăng thêm là lỗi gì?'),L('kinds of error (DPDFNet2)','từng loại lỗi (DPDFNet2)'),ex,L('missing words, wrong consonants and vowels; not words wrong in tone alone','bỏ sót từ, sai phụ âm hoặc nguyên âm; không phải từ chỉ sai thanh')),
     ('sec:first',L('The same for men and women?','Nam và nữ có như nhau không?'),L('split by the sex of the speaker','tách theo giới tính người nói'),ex,L('same direction; in our babble of male voices women lose more words','cùng chiều; với tiếng nền toàn giọng nam, giọng nữ mất nhiều từ hơn')),
     ('sec:real',L('Is the gain for tone real?','Mức tăng về thanh có thật không?'),L('classifiers that never met enhanced speech or the test noise; pitch trackers','bộ phân loại chưa gặp tiếng nói đã khử nhiễu hay nhiễu kiểm tra; bộ trích cao độ'),rg,L('yes, with DPDFNet2 and HarmoChrono; with GTCRN small and not for every input','có, với DPDFNet2 và HarmoChrono; với GTCRN thì nhỏ và không đúng với mọi đầu vào')),
     ('sec:cause',L('Is the pitch contour to blame?','Có phải do đường cao độ không?'),L('both signals with the same clean contour (DPDFNet2)','hai tín hiệu mang cùng đường cao độ sạch (DPDFNet2)'),rg,L('not for most of the loss, in babble','không, với phần lớn số từ mất, khi có tiếng nhiều người nói')),
     ('sec:cause',L('Is the spectral envelope?','Có phải do đường bao phổ không?'),L('both signals with the same clean voice source (DPDFNet2)','hai tín hiệu mang cùng nguồn giọng sạch (DPDFNet2)'),rg,L('it costs words, in babble','có làm mất từ, khi có tiếng nhiều người nói')),
     ('sec:cause',L('Which part of the syllable?','Phần nào của âm tiết?'),L('only the onsets, or equally long parts of the rhymes, enhanced (DPDFNet2)','chỉ khử nhiễu âm đầu, hoặc chỉ một phần vần dài bằng âm đầu (DPDFNet2)'),rg,L('the onset costs more','âm đầu làm mất nhiều từ hơn')),
     ('sec:inside',L('Does the gain reach the recogniser?','Hệ nhận dạng có hưởng lợi không?'),L('probes on the encoders; minimal pairs (DPDFNet2)','bộ dò trên bộ mã hóa; cặp tối thiểu (DPDFNet2)'),rg,L('no gain for tone at the output of the encoders; the onset loses most','ở đầu ra bộ mã hóa, thanh không được lợi; âm đầu mất nhiều nhất')),
     ('sec:use',L('Which signal should a system use?','Hệ thống nên dùng tín hiệu nào?'),L('50\\% mix; tuning, learned mix, recognisers that read both signals (DPDFNet2)','bản trộn 50\\%; tinh chỉnh, cổng trộn, hệ đọc cả hai tín hiệu (DPDFNet2)'),rg,L(f'the mix: WER {sg(m[0])} and {sg(m[1])} points against noisy; no other use of the enhanced signal beats it',f'bản trộn: WER {sg(m[0])} và {sg(m[1])} điểm so với tín hiệu có nhiễu; không cách dùng tín hiệu đã khử nhiễu nào khác hơn được')),
     ('sec:rep',L('Does it hold elsewhere?','Ở dữ liệu khác có vậy không?'),L('interviews with added noise; natural noise; weaker noise','lời phỏng vấn trộn nhiễu; nhiễu tự nhiên; nhiễu yếu hơn'),rg,L('interviews: yes; natural and weak noise: small or unclear for the Vietnamese recognisers','lời phỏng vấn: có; nhiễu tự nhiên và nhiễu yếu: nhỏ hoặc không rõ với các hệ nhận dạng tiếng Việt'))]
    s=['\\begin{tabular}{@{}l@{\\hspace{6pt}}P{.225\\textwidth}@{\\hspace{7pt}}P{.32\\textwidth}@{\\hspace{7pt}}l@{\\hspace{7pt}}P{'+L('.23','.225')+'\\textwidth}@{}}\\toprule',L('Sec. & Question & What we compare & Status & Answer','Mục & Câu hỏi & So sánh & Loại & Trả lời')+'\\\\ \\midrule']; s+=[f'\\psec{{{a}}} & {b} & {c} & {d_} & {e}\\\\' for a,b,c,d_,e in S]; s.append('\\bottomrule\\end{tabular}'); write('tab_overview','\n'.join(s)+'\n')
def errors():
    # the rise in WER with DPDFNet2 by kind of error (exploratory): errors per 100 reference words on the noisy signal and change, four noise conditions pooled
    r=lambda a,p,m:A[(A.asr==a)&(A.scope=='pooled')&(A.proc==p)&(A.measure==m)].iloc[0]; two=(('zipformer','Zipformer'),('PhoWhisper fp16','PhoWhisper'))
    s=['\\begin{tabular}{@{}l@{\\hspace{8pt}}r@{\\hspace{6pt}}r@{\\hspace{10pt}}r@{\\hspace{6pt}}r@{}}\\toprule',' & '+' & '.join(f'\\multicolumn{{2}}{{c}}{{{n}}}' for _,n in two)+'\\\\ \\cmidrule(r{6pt}){2-3}\\cmidrule{4-5}',L('Kind of error','Loại lỗi')+(' & '+L('Noisy & DP','Có nhiễu & DP'))*2+'\\\\ \\midrule']
    for m,n in(('dele',L('Word missing','Bỏ sót từ')),('ins',L('Word added','Thừa từ')),('toneonly',L('Wrong word: only the tone','Sai từ: chỉ sai thanh')),('segonly',L('Wrong word: only consonant or vowel','Sai từ: chỉ sai phụ âm, nguyên âm')),('segtone',L('Wrong word: both','Sai từ: sai cả hai')),('err',L('All (WER)','Tổng (WER)'))):
        c=[]
        for a,_ in two: x=r(a,'dpdfnet2',m); c+=[dec(x['value']-x['diff']),(sg(x['diff']) if x['lo']>0 or x['hi']<0 else f"({sg(x['diff']) if round(x['diff'],1) else dec(0.)})")]
        s.append(('\\midrule ' if m=='err' else '')+n+' & '+' & '.join(c)+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_errors','\n'.join(s)+'\n')
def bysex():
    # WER of men and women as speakers of the test sentences (exploratory, code/eval_extra.py): noisy signal, change with DPDFNet2 and with the 50% mix
    X=json.load(open(ROOT+'/results/paper/eval_extra.json')); two=('Zipformer','PhoWhisper'); c=lambda r:sg(r['est']) if r['lo']>0 or r['hi']<0 else f"({sg(r['est']) if round(r['est'],1) else dec(0.)})"
    s=['\\begin{tabular}{@{}l@{\\hspace{4pt}}l@{\\hspace{7pt}}c@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{\\hspace{9pt}}c@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{}}\\toprule',' & & '+' & '.join(f'\\multicolumn{{3}}{{c}}{{{n}}}' for n in two)+'\\\\ \\cmidrule(r{6pt}){3-5}\\cmidrule{6-8}',L('Noise & Speaker','Nhiễu & Người nói')+(' & '+L('Noisy & DP & 50\\%','Có nhiễu & DP & 50\\%'))*2+'\\\\ \\midrule']
    for z,zn in(('babble',L('Babble','Nhiều người nói')),('env',L('Environm.','Môi trường'))):
        for k,(x,xn) in enumerate((('MALE',L('men','nam')),('FEMALE',L('women','nữ')))): s.append((zn if k==0 else '')+f' & {xn} & '+' & '.join(f"{dec(X[f'main|WER {a}|{z}|{x}|noisy']['value'])} & {c(X[f'main|WER {a}|{z}|{x}|dpdfnet2'])} & {c(X[f'main|WER {a}|{z}|{x}|mix50'])}" for a in two)+'\\\\')
        if z=='babble': s.append('\\midrule')
    s.append('\\bottomrule\\end{tabular}'); write('tab_sex','\n'.join(s)+'\n')
opt=lambda n,d:next((a.split('=',1)[1] for a in sys.argv[4:] if a.startswith(n+'=')),ROOT+'/results/'+d)          # joint=, two=, long=, rep=: other result files, for trials
JS,TS,LS,RS=opt('joint','mechanism/joint_stats.json'),opt('two','mechanism/two_stats.json'),opt('long','mechanism/long_stats.json'),opt('rep','replication/rep_stats.json')
EXTRA='extra' in sys.argv[4:]
if EXTRA and os.path.exists(JS): joint()
if os.path.exists(RS): rep()
main(); overview(); errors(); bysex(); ES=ROOT+'/results/mechanism/enc_stats.json'
if M: controls()
if EXTRA:
    tones()
    if os.path.exists(ES): probes()
