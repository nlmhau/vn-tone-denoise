# Figures of the paper, drawn from the stored result files. usage: paper_figs.py <repo root> <out folder> [en|vi]
import sys,json,os,numpy as np,pandas as pd,matplotlib as mpl; mpl.use('pdf'); import matplotlib.pyplot as plt
ROOT,OUT=sys.argv[1:3]; LG=sys.argv[3] if len(sys.argv)>3 else 'en'; os.makedirs(OUT,exist_ok=True); L=lambda e,v:e if LG=='en' else v
mpl.rcParams.update({'font.family':'serif','font.serif':['Liberation Serif','Times New Roman','DejaVu Serif'],'font.size':8,'pdf.fonttype':42,'axes.linewidth':.5,'axes.edgecolor':'#8a8a8a','xtick.color':'#444','ytick.color':'#222','xtick.major.width':.5,'ytick.major.width':0,'xtick.major.size':2.5,'ytick.major.size':0,'axes.labelcolor':'#222','text.color':'#191919','svg.fonttype':'none'})
INK,MUTE,GRID='#191919','#666666','#e4e4e4'; COL=dict(tone='#191919',zipformer='#257de0',pho='#f47230',large='#00b894'); MK=dict(zipformer='o',pho='s',large='^')
A=pd.DataFrame(json.load(open(ROOT+'/results/paper/asr_stats.json'))); T=json.load(open(ROOT+'/results/paper/tone_stats.json'))
asr=lambda a,p,sc='pooled':A[(A.asr==a)&(A.proc==p)&(A.scope==sc)&(A.measure=='err')].iloc[0]
def pick(a,p): return asr({'zipformer':'zipformer','large':'Whisper-large-v3','pho':'PhoWhisper fp16' if p in('hc','mix50hc') else 'PhoWhisper int8'}[a],p)
def pts(ax,x,y,lo,hi,c,m='o',ms=4.4): ax.plot([lo,hi],[y,y],color=c,lw=1.3,solid_capstyle='butt',zorder=3); ax.plot([x],[y],marker=m,ms=ms,mfc=c,mec='white',mew=.5,ls='',zorder=4)
def base(ax,x0=0):
    ax.axvline(x0,color=MUTE,lw=.8,ls=(0,(6,4)),zorder=1); ax.grid(axis='x',color=GRID,lw=.5,zorder=0); ax.set_axisbelow(True)
    for s in('top','right','left'): ax.spines[s].set_visible(False)
def fig1():
    rows=[('gtcrn','GTCRN'),('dpdfnet2','DPDFNet2'),('hc','HarmoChrono'),('mix50',L('DPDFNet2, 50% mix','DPDFNet2, trộn 50%')),('mix50hc',L('HarmoChrono, 50% mix','HarmoChrono, trộn 50%'))]; Y=[4.6,3.6,2.6,1.2,.2]
    f,(a,b)=plt.subplots(1,2,figsize=(3.5,2.25),sharey=True,gridspec_kw=dict(wspace=.07,width_ratios=[1,1.12]))
    for (p,n),y in zip(rows,Y):
        t=T['C|clean|pooled|'+p]; pts(a,t['diff'],y,t['lo'],t['hi'],COL['tone'],'D',4)
        for k,(m,dy) in enumerate((('zipformer',.24),('pho',0),('large',-.24))): r=pick(m,p); pts(b,r['diff'],y+dy,r.lo,r.hi,COL[m],MK[m])
    for ax in(a,b): base(ax); ax.set_ylim(-.35,5.1); ax.axhline(1.9,color=GRID,lw=.8,zorder=0)
    a.set_yticks(Y); a.set_yticklabels([n for _,n in rows]); a.set_xlim(-1,15); a.set_xticks([0,5,10,15]); b.set_xlim(-3.6,15); b.set_xticks([0,5,10,15])
    a.set_title(L('Tone accuracy','Độ đúng thanh điệu'),fontsize=8,loc='left',pad=11,weight='bold'); b.set_title(L('Word error rate','Tỷ lệ lỗi từ (WER)'),fontsize=8,loc='left',pad=11,weight='bold')
    a.text(0,1.02,L('points, right = better','điểm, phải = tốt hơn'),transform=a.transAxes,fontsize=6.6,color=MUTE); b.text(0,1.02,L('points, right = worse','điểm, phải = kém hơn'),transform=b.transAxes,fontsize=6.6,color=MUTE)
    h=[plt.Line2D([],[],marker=MK[m],color=COL[m],mec='white',mew=.8,ms=5,lw=1.4,label=n) for m,n in(('zipformer','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3'))]; b.legend(handles=h,loc='lower right',bbox_to_anchor=(1.03,.04),frameon=False,fontsize=6.4,handlelength=1.3,labelspacing=.3,borderpad=0)
    f.savefig(f'{OUT}/fig_paradox_{LG}.pdf',bbox_inches='tight',pad_inches=.02); plt.close(f)
fig1()
def fig2():
    # change against the noisy signal by share of the enhanced signal (DPDFNet2) in the mix; tone = frozen classifier C with boundaries from clean speech
    M=json.load(open(ROOT+'/results/mechanism/mech_stats.json'))['acc']; X=[0,25,50,75,100]; P=['mix25','mix50','mix75','dpdfnet2']; t=[M[f'tone_C_frozen|clean|{p}'] for p in P]
    S=[(COL['tone'],'D',[0]+[r['diff'] for r in t],[0]+[r['ci'][0] for r in t],[0]+[r['ci'][1] for r in t],L('Tone accuracy','Độ đúng thanh điệu'))]
    for a,k,n in(('PhoWhisper fp16','pho','PhoWhisper WER'),('zipformer','zipformer','Zipformer WER')): r=[asr(a,p) for p in P]; S.append((COL[k],MK[k],[0]+[x['diff'] for x in r],[0]+[x.lo for x in r],[0]+[x.hi for x in r],n))
    f,a=plt.subplots(figsize=(3.5,1.95)); a.axhline(0,color=MUTE,lw=.8,ls=(0,(6,4)),zorder=1); a.grid(axis='y',color=GRID,lw=.5,zorder=0); a.set_axisbelow(True)
    for c,m,y,lo,hi,n in S: a.fill_between(X,lo,hi,color=c,alpha=.14,lw=0,zorder=2); a.plot(X,y,color=c,lw=1.5,marker=m,ms=4.4,mec='white',mew=.5,zorder=3,label=n)
    for s in('top','right','left'): a.spines[s].set_visible(False)
    a.set_xticks(X); a.set_xticklabels([f'{x}%' for x in X]); a.set_xlim(-3,103); a.set_xlabel(L('Share of the enhanced signal in the mix','Tỷ lệ tín hiệu đã khử nhiễu trong bản trộn'),fontsize=7.6); a.set_ylabel(L('Change (points)','Thay đổi (điểm)'),fontsize=7.6); a.legend(loc='upper left',frameon=False,fontsize=6.8,handlelength=1.8,labelspacing=.3,borderpad=0)
    f.savefig(f'{OUT}/fig_mix_{LG}.pdf',bbox_inches='tight',pad_inches=.02); plt.close(f)
if os.path.exists(ROOT+'/results/mechanism/mech_stats.json'): fig2()
