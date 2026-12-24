# LaTeX tables of the paper, written from the stored result files (no number is typed by hand). usage: paper_tables.py <repo root> <out folder> en|vi
import sys,json,os,pandas as pd; ROOT,OUT,LG=sys.argv[1:4]; os.makedirs(OUT,exist_ok=True); L=lambda e,v:e if LG=='en' else v
A=pd.DataFrame(json.load(open(ROOT+'/results/paper/asr_stats.json'))); T=json.load(open(ROOT+'/results/paper/tone_stats.json')); R=[json.loads(l) for l in open(ROOT+'/results/results_500.jsonl',encoding='utf-8')]
q=pd.DataFrame([dict(noise=r['noise'],snr=r['snr'],proc=r['proc'],stoi=r.get('stoi'),pesq=r.get('pesq')) for r in R if r['proc']!='clean']); Q=q.groupby(['noise','snr','proc'])[['stoi','pesq']].mean(); MS=ROOT+'/results/mechanism/mech_stats.json'; M=json.load(open(MS)) if os.path.exists(MS) else None
wer=lambda a,sc,p:float(A[(A.asr==a)&(A.scope==sc)&(A.proc==p)&(A.measure=='err')].value.iloc[0]); dec=lambda x,n=1:(f'{x:.{n}f}' if LG=='en' else f'{x:.{n}f}'.replace('.',',')); sg=lambda x,n=1:('$+$' if x>=0 else '$-$')+dec(abs(x),n)
def write(n,s): open(f'{OUT}/{n}_{LG}.tex','w',encoding='utf-8').write('% written by code/paper_tables.py, do not edit\n'+s)
def cleanwer():
    d=pd.read_csv(ROOT+'/results/paper/asr_clips.csv.gz'); c=d[d.proc=='clean'].groupby('asr')[['err','n']].sum(); return (100*c.err/c.n).to_dict()
def main():
    N=dict(noisy=L('Noisy','Nhiễu'),gtcrn='GTCRN',dpdfnet2='DPDFNet2',hc='HarmoChrono',mix50=L('50\\% mix','Trộn 50\\%')); C=cleanwer(); s=['\\begin{tabular}{@{}l@{\\hspace{4pt}}l@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{\\hspace{6pt}}c@{\\hspace{7pt}}c@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{}}\\toprule',L(' & & & & Tone & \\multicolumn{3}{c}{WER $\\downarrow$}\\\\ \\cmidrule(l){6-8}\nNoise & Signal & STOI & PESQ & acc.\\,$\\uparrow$ & Zipf. & PhoW. & Whis.\\\\ \\midrule',' & & & & Thanh & \\multicolumn{3}{c}{WER $\\downarrow$}\\\\ \\cmidrule(l){6-8}\nNhiễu & Tín hiệu & STOI & PESQ & điệu\\,$\\uparrow$ & Zipf. & PhoW. & Whis.\\\\ \\midrule')]
    s.append(f"{L('None','Không')} & {L('Clean','Sạch')} & -- & -- & {dec(T['C|clean|pooled|clean']['acc'])} & {dec(C['zipformer'])} & {dec(C['PhoWhisper int8'])} & {dec(C['Whisper-large-v3'])}\\\\")
    for nz,sn in(('babble',0),('babble',5),('env',0),('env',5)):
        s.append('\\midrule'); sc=f'{nz} {sn}'; row=[]; P=list(N)
        for k,p in enumerate(P):
            if p=='hc': u=(M or {}).get('quality',{}).get(f'{nz}_{sn}_hc'); st=(u['stoi'],u['pesq']) if u else None
            else: st=tuple(Q.loc[(nz,sn,p)])
            v=[T[f'C|clean|{sc}|{p}']['acc'],wer('zipformer',sc,p),wer('PhoWhisper fp16' if p=='hc' else 'PhoWhisper int8',sc,p),wer('Whisper-large-v3',sc,p)]; row.append((p,st,v))
        best=[max(r[2][0] for r in row)]+[min(round(r[2][j],1) for r in row) for j in(1,2,3)]
        for k,(p,st,v) in enumerate(row):
            b=lambda j:('\\textbf{%s}'%dec(v[j]) if round(v[j],1)==round(best[j],1) else dec(v[j]))+('$^{*}$' if p=='hc' and j==2 else ''); nm={0:L(f'Babble',f'Nhiều'),1:L(f'{sn}\\,dB','người nói') if nz=='babble' else f'{sn}\\,dB',2:f'{sn}\\,dB' if LG!='en' and nz=='babble' else ''}
            lab=(nm.get(k,'') if nz=='babble' else {0:L('Environm.','Môi trường'),1:f'{sn}\\,dB'}.get(k,'')); s.append(f"{lab} & {N[p]} & {dec(st[0],2) if st else '@@'} & {dec(st[1],2) if st else '@@'} & {b(0)} & {b(1)} & {b(2)} & {b(3)}\\\\")
    s.append('\\bottomrule\\end{tabular}'); write('tab_main','\n'.join(s)+'\n')
def controls():
    # change caused by each enhancer for tone and segment classifiers, trained without (natural) and with (multi) enhanced speech; boundaries from clean speech; values whose 95% interval includes zero are in parentheses
    E=('gtcrn','dpdfnet2','hc'); G=M['acc']; nm=dict(tone=L('Tone','Thanh'),onset=L('Onset','Âm đầu'),vowel=L('Vowel','Nguyên âm'),coda=L('Coda','Âm cuối'))
    s=['\\begin{tabular}{@{}l@{\\hspace{3pt}}l@{\\hspace{5pt}}c@{\\hspace{5pt}}c@{\\hspace{4pt}}c@{\\hspace{4pt}}c@{\\hspace{8pt}}c@{\\hspace{5pt}}c@{\\hspace{4pt}}c@{\\hspace{4pt}}c@{}}\\toprule',L(' & & \\multicolumn{4}{c}{Natural training} & \\multicolumn{4}{c}{Multi training}\\\\ \\cmidrule(r{6pt}){3-6}\\cmidrule{7-10}\nTarget & & Noisy & GT & DP & HC & Noisy & GT & DP & HC\\\\ \\midrule',' & & \\multicolumn{4}{c}{Huấn luyện tự nhiên} & \\multicolumn{4}{c}{Huấn luyện đa điều kiện}\\\\ \\cmidrule(r{6pt}){3-6}\\cmidrule{7-10}\nĐích & & Nhiễu & GT & DP & HC & Nhiễu & GT & DP & HC\\\\ \\midrule')]
    def cell(n,p): r=G[f'{n}|clean|{p}']; t=sg(r['diff']); return t if r['ci'][0]>0 or r['ci'][1]<0 else f'({t})'
    for t,v in (('tone','C'),('tone','A'),('tone','B'),('onset','B'),('vowel','B'),('coda','B')):
        if (t,v)==('onset','B'): s.append('\\midrule')
        r=[]
        for reg in('nat','multi'): n=f'tone_{v}_frozen' if (t,reg)==('tone','multi') else f'{t}_{v}_{reg}'; r+=[dec(G[f'{n}|clean|noisy']['acc'])]+[cell(n,p) for p in E]
        s.append(f'{nm[t]} & {v} & '+' & '.join(r)+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_controls','\n'.join(s)+'\n')
def tones():
    # recall of each tone (exploratory), frozen classifier C, boundaries from clean speech, four noise conditions pooled
    v=(lambda x:'\\vi{%s}'%x) if LG=='en' else (lambda x:'\\emph{%s}'%x); NM=[('ngang','ngang','ma'),('huyen','huyền','mà'),('sac','sắc','má'),('hoi','hỏi','mả'),('nga','ngã','mã'),('nang','nặng','mạ')]; r=lambda t,p:T[f'recall|C|{t}|{p}']; N=sum(r(t,'clean')['n'] for t,_,_ in NM)
    s=['\\begin{tabular}{@{}l@{\\hspace{4pt}}l@{\\hspace{8pt}}c@{\\hspace{8pt}}c@{\\hspace{6pt}}c@{\\hspace{8pt}}c@{\\hspace{6pt}}c@{\\hspace{6pt}}c@{}}\\toprule',L('Tone & & Share & Clean & Noisy & GT & DP & HC\\\\ \\midrule','Thanh & & Tỷ lệ & Sạch & Nhiễu & GT & DP & HC\\\\ \\midrule')]
    for t,nm,ex in NM: assert all(r(t,p)['lo']>0 for p in('gtcrn','dpdfnet2','hc')); s.append(f"{v(nm)} & {v(ex)} & {dec(100*r(t,'clean')['n']/N)} & {dec(r(t,'clean')['recall'])} & {dec(r(t,'noisy')['recall'])} & "+' & '.join(sg(r(t,p)['diff']) for p in('gtcrn','dpdfnet2','hc'))+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_tones','\n'.join(s)+'\n')
def probes():
    # linear probes on the final encoder output of each recogniser, trained on clean and noisy clips (test M4 = the DP column); values whose 95% interval includes zero are in parentheses
    E=json.load(open(ES)); nm=dict(tone=L('Tone','Thanh'),onset=L('Onset','Âm đầu'),vowel=L('Vowel','Nguyên âm'),coda=L('Coda','Âm cuối')); s=['\\begin{tabular}{@{}l@{\\hspace{8pt}}l@{\\hspace{8pt}}c@{\\hspace{8pt}}c@{\\hspace{8pt}}c@{\\hspace{6pt}}c@{\\hspace{6pt}}c@{}}\\toprule',L('Recogniser & Target & Clean & Noisy & GT & DP & HC\\\\','Hệ nhận dạng & Đích & Sạch & Nhiễu & GT & DP & HC\\\\')]
    for m,mn in(('zip','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3')):
        s.append('\\midrule')
        for k,t in enumerate(nm):
            r=E[f"{m}|{E['last'][m]}|nat|{t}"]; c=lambda p:(lambda x:x if r[p]['ci'][0]>0 or r[p]['ci'][1]<0 else f'({x})')(sg(r[p]['diff'])); s.append(f"{mn if k==0 else ''} & {nm[t]} & {dec(r['clean']['acc'])} & {dec(r['noisy']['acc'])} & "+' & '.join(c(p) for p in('gtcrn','dpdfnet2','hc'))+'\\\\')
    s.append('\\bottomrule\\end{tabular}'); write('tab_probes','\n'.join(s)+'\n')
main(); tones(); ES=ROOT+'/results/mechanism/enc_stats.json'
if M: controls()
if os.path.exists(ES): probes()
