#!/usr/bin/env python3
# Checks that the numbers printed in the text of both versions of the paper equal the stored statistics (tables and figures are generated from the same files).
# A sentence may also stand in the supplement (paper/supplement.tex, paper/supplement_vi.tex); the other text of the supplement is written by code/paper_supp.py from the same files.
# usage: check_paper.py [repo root]. Prints one line per statement and "ALL OK" if every sentence is found with the computed numbers.
import sys,json,os,re; R=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd=lambda f:json.load(open(R+'/results/'+f)); A={(r['asr'],r['scope'],r['proc'],r['measure']):r for r in rd('paper/asr_stats.json')}; T=rd('paper/tone_stats.json'); M=rd('mechanism/mech_stats.json') if os.path.exists(R+'/results/mechanism/mech_stats.json') else {}; X=rd('mechanism/mech_extra.json') if os.path.exists(R+'/results/mechanism/mech_extra.json') else {}
sq=lambda s:re.sub(r'\s+',' ',re.sub(r'(?<!\\)%.*','',s)); EN=sq(' '.join(open(f'{R}/paper/{f}',encoding='utf-8').read() for f in('main.tex','sec_front.tex','sec_results.tex','sec_end.tex') if os.path.exists(f'{R}/paper/{f}'))); VI=sq(' '.join(open(f'{R}/paper/{f}',encoding='utf-8').read() for f in('main_vi.tex','vi_front.tex','vi_results.tex','vi_end.tex') if os.path.exists(f'{R}/paper/{f}')))
n=lambda x,k=1:f'{x:.{k}f}'; s=lambda x,k=1:('+' if x>=0 else '-')+f'{abs(x):.{k}f}'; bad=[0]; seen={'en':[],'vi':[]}
# sentences that left the paper for want of space stand in the supplement and are checked in the same way
SUP={lg:(sq(open(f'{R}/paper/{f}',encoding='utf-8').read()) if os.path.exists(f'{R}/paper/{f}') else '') for lg,f in(('en','supplement.tex'),('vi','supplement_vi.tex'))}
def say(what,en,vi=None):
    # en: expected English text; vi: expected Vietnamese text (default: the numbers of en with decimal commas are not checked). The text must stand in the paper or, in both languages, in the supplement.
    place=set()
    for lang,exp,src in(('en',en,EN),('vi',vi,VI)):
        if exp is None: continue
        exp=sq(exp); inp=exp in src; ok=inp or exp in SUP[lang]; bad[0]+=not ok; place.add('paper' if inp else 'supplement' if ok else 'nowhere')
        if inp: seen[lang].append(exp)
        print('OK  ' if ok else 'FAIL',lang,what+('' if inp or not ok else ' [supplement]'),'' if ok else '| expected: '+exp)
    if place=={'paper','supplement'}: bad[0]+=1; print('FAIL',what,'| in the paper in one language, in the supplement in the other')
def v(t): return re.sub(r'(?<=\d)\.(?=\d)','{,}',t) if '$' in t else re.sub(r'(?<=\d)\.(?=\d)',',',t)   # decimal comma, braces inside math
def tone(var,p,b='clean',sc='pooled'): return T[f'{var}|{b}|{sc}|{p}']
E3=('gtcrn','dpdfnet2','hc'); RG=(('zipformer',)*3,('PhoWhisper fp16',)*3,('Whisper-large-v3',)*3); pairs=[(a,p) for g in RG for a,p in zip(g,E3)]
D=lambda a,p,m='err',sc='pooled':A[a,sc,p,m]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paper_statements.py'),encoding='utf-8').read())
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paper_statements_iv.py'),encoding='utf-8').read())
# every number in the English prose needs a checked statement or a line in paper_setup.txt (phrase, tab, source); the Vietnamese text must contain the same numbers
import collections as _c; SU=[l.rstrip('\n').split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paper_setup.txt'),encoding='utf-8') if l.strip() and l[0]!='#']
HIDE=r'\\newcommand\{.*?\\begin\{document\}|\\\\\[2pt\]|\\(?:cite|ref|label|input|includegraphics|bibliography|bibliographystyle|usepackage|documentclass|begin|end)(?:\[[^\]]*\])*\{[^}]*\}(?:\{[^}]*\})?|DPDFNet2|ESC-50|wav2vec\\,2\.0|-v3\b|\b[HQ][1-4]\b'
hide=lambda t:re.sub(HIDE,lambda m:' '*len(m.group(0)),t); NUM=r'\d(?:[\d.,]|\{,\})*\d|\d'
def loose(src):
    t=hide(src); mark=bytearray(len(t))
    for e in seen['en']+[r[0] for r in SU]:
        e=sq(e); i=src.find(e)
        if i<0: bad[0]+=1; print('FAIL en set-up phrase not in the text | '+e)
        while i>=0: mark[i:i+len(e)]=b'\1'*len(e); i=src.find(e,i+1)
    return [t[max(0,m.start()-45):m.end()+35] for m in re.finditer(NUM,t) if not all(mark[m.start():m.end()])]
r=loose(EN); bad[0]+=len(r); print('numbers in the English prose without a source:',len(r)); [print('   ...'+x+'...') for x in r]
def nums(src,vi):
    f=lambda x:float((x.replace('{,}',',').replace('.','') if re.fullmatch(r'\d{1,3}(\.\d{3})+',x) else x.replace('{,}',',')).replace(',','.') if vi else x.replace(',','')); return _c.Counter(f(m) for m in re.findall(NUM,hide(src)))
a,b=nums(EN,False),nums(VI,True); a.pop(0,None); b.pop(0,None); d1,d2=a-b,b-a; bad[0]+=sum(d1.values())+sum(d2.values()); print('numbers only in the English text:',dict(d1),'| only in the Vietnamese text:',dict(d2))
print('ALL OK' if not bad[0] else f'{bad[0]} MISMATCH'); sys.exit(bool(bad[0]))
