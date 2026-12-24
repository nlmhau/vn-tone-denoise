#!/usr/bin/env python3
# Checks that the numbers printed in the text of both versions of the paper equal the stored statistics (tables and figures are generated from the same files).
# usage: check_paper.py [repo root]. Prints one line per statement and "ALL OK" if every sentence is found with the computed numbers.
import sys,json,os,re; R=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rd=lambda f:json.load(open(R+'/results/'+f)); A={(r['asr'],r['scope'],r['proc'],r['measure']):r for r in rd('paper/asr_stats.json')}; T=rd('paper/tone_stats.json'); M=rd('mechanism/mech_stats.json') if os.path.exists(R+'/results/mechanism/mech_stats.json') else {}; X=rd('mechanism/mech_extra.json') if os.path.exists(R+'/results/mechanism/mech_extra.json') else {}
sq=lambda s:re.sub(r'\s+',' ',re.sub(r'(?<!\\)%.*','',s)); EN=sq(' '.join(open(f'{R}/paper/{f}',encoding='utf-8').read() for f in('main.tex','sec_front.tex','sec_results.tex','sec_end.tex') if os.path.exists(f'{R}/paper/{f}'))); VI=sq(' '.join(open(f'{R}/paper/{f}',encoding='utf-8').read() for f in('main_vi.tex','vi_front.tex','vi_results.tex','vi_end.tex') if os.path.exists(f'{R}/paper/{f}')))
n=lambda x,k=1:f'{x:.{k}f}'; s=lambda x,k=1:('+' if x>=0 else '-')+f'{abs(x):.{k}f}'; bad=[0]
def say(what,en,vi=None):
    # en: expected English text; vi: expected Vietnamese text (default: the numbers of en with decimal commas are not checked)
    for lang,exp,src in(('en',en,EN),('vi',vi,VI)):
        if exp is None: continue
        exp=sq(exp); ok=exp in src; bad[0]+=not ok; print('OK  ' if ok else 'FAIL',lang,what,'' if ok else '| expected: '+exp)
def v(t): return re.sub(r'(?<=\d)\.(?=\d)','{,}',t) if '$' in t else re.sub(r'(?<=\d)\.(?=\d)',',',t)   # decimal comma, braces inside math
def tone(var,p,b='clean',sc='pooled'): return T[f'{var}|{b}|{sc}|{p}']
E3=('gtcrn','dpdfnet2','hc'); RG=(('zipformer','zipformer','zipformer'),('PhoWhisper int8','PhoWhisper int8','PhoWhisper fp16'),('Whisper-large-v3',)*3); pairs=[(a,p) for g in RG for a,p in zip(g,E3)]
D=lambda a,p,m='err',sc='pooled':A[a,sc,p,m]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'paper_statements.py'),encoding='utf-8').read())
print('ALL OK' if not bad[0] else f'{bad[0]} MISMATCH'); sys.exit(bool(bad[0]))
