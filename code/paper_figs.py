# Figures of the paper, drawn from the stored result files. usage: paper_figs.py <repo root> <out folder> [en|vi] [extra]
# Without "extra" only the figures that the paper prints are drawn; with it also fig_example, fig_mix and fig_layers (encoder probes by depth) of the earlier versions.
import sys,json,os,numpy as np,pandas as pd,matplotlib as mpl; mpl.use('pdf'); import matplotlib.pyplot as plt
ROOT,OUT=sys.argv[1:3]; LG=sys.argv[3] if len(sys.argv)>3 else 'en'; EXTRA='extra' in sys.argv[4:]; os.makedirs(OUT,exist_ok=True); L=lambda e,v:e if LG=='en' else v
mpl.rcParams.update({'font.family':'serif','font.serif':['Liberation Serif','Times New Roman','DejaVu Serif'],'font.size':8,'pdf.fonttype':42,'axes.linewidth':.5,'axes.edgecolor':'#8a8a8a','xtick.color':'#444','ytick.color':'#222','xtick.major.width':.5,'ytick.major.width':0,'xtick.major.size':2.5,'ytick.major.size':0,'axes.labelcolor':'#222','text.color':'#191919','svg.fonttype':'none'})
INK,MUTE,GRID='#191919','#666666','#e4e4e4'; COL=dict(tone='#191919',zipformer='#257de0',pho='#f47230',large='#00b894'); MK=dict(zipformer='o',pho='s',large='^')
A=pd.DataFrame(json.load(open(ROOT+'/results/paper/asr_stats.json'))); T=json.load(open(ROOT+'/results/paper/tone_stats.json'))
asr=lambda a,p,sc='pooled':A[(A.asr==a)&(A.proc==p)&(A.scope==sc)&(A.measure=='err')].iloc[0]
def pick(a,p): return asr({'zipformer':'zipformer','large':'Whisper-large-v3','pho':'PhoWhisper fp16'}[a],p)
def pts(ax,x,y,lo,hi,c,m='o',ms=4.4): ax.plot([lo,hi],[y,y],color=c,lw=1.3,solid_capstyle='butt',zorder=3); ax.plot([x],[y],marker=m,ms=ms,mfc=c,mec='white',mew=.5,ls='',zorder=4)
def base(ax,x0=0):
    ax.axvline(x0,color=MUTE,lw=.8,ls=(0,(6,4)),zorder=1); ax.grid(axis='x',color=GRID,lw=.5,zorder=0); ax.set_axisbelow(True)
    for s in('top','right','left'): ax.spines[s].set_visible(False)
IV=ROOT+'/results/intervention/iv_stats.json'
def fig1():
    rows=[('gtcrn','GTCRN'),('dpdfnet2','DPDFNet2'),('hc','HarmoChrono'),('fine',L('DPDFNet2, fine part','DPDFNet2, phần mịn')),('broad',L('DPDFNet2, broad part','DPDFNet2, phần thô')),('mix50',L('DPDFNet2, 50% mix','DPDFNet2, trộn 50%')),('mix50hc',L('HarmoChrono, 50% mix','HarmoChrono, trộn 50%'))]; Y=[7,6,5,3.6,2.6,1.2,.2]; JS=json.load(open(IV)); two=lambda a,p:JS[f'S|tone C|DPDFNet2, {p} part alone - noisy' if a=='tone' else f'S|{a}|{p} part alone - noisy']      # fine and broad part of the gain: docs/protocol_intervention.md, part S
    f,(a,b)=plt.subplots(1,2,figsize=(3.5,1.62),sharey=True,gridspec_kw=dict(wspace=.07,width_ratios=[1,1.12]))
    for (p,n),y in zip(rows,Y):
        if p in('fine','broad'):
            q=two('tone',p); pts(a,q['est'],y,q['lo'],q['hi'],COL['tone'],'D',4)
            for m,s,dy in(('zipformer','zip',.26),('pho','pho',0),('large','large',-.26)): q=two(s,p); pts(b,q['est'],y+dy,q['lo'],q['hi'],COL[m],MK[m])
            continue
        t=T['C|clean|pooled|'+p]; pts(a,t['diff'],y,t['lo'],t['hi'],COL['tone'],'D',4)
        for k,(m,dy) in enumerate((('zipformer',.26),('pho',0),('large',-.26))): r=pick(m,p); pts(b,r['diff'],y+dy,r.lo,r.hi,COL[m],MK[m])
    for ax in(a,b): base(ax); ax.set_ylim(-.35,7.5); [ax.axhline(z,color=GRID,lw=.8,zorder=0) for z in(1.9,4.3)]
    a.set_yticks(Y); a.set_yticklabels([n for _,n in rows]); a.set_xlim(-1,15); a.set_xticks([0,5,10,15]); b.set_xlim(-3.6,15); b.set_xticks([0,5,10,15])
    a.set_title(L('Tone accuracy','Độ đúng thanh điệu'),fontsize=8,loc='left',pad=11,weight='bold'); b.set_title(L('Word error rate','Tỷ lệ lỗi từ (WER)'),fontsize=8,loc='left',pad=11,weight='bold')
    a.text(0,1.02,L('points, right = better','điểm, phải = tốt hơn'),transform=a.transAxes,fontsize=6.6,color=MUTE); b.text(0,1.02,L('points, right = worse','điểm, phải = kém hơn'),transform=b.transAxes,fontsize=6.6,color=MUTE)
    h=[plt.Line2D([],[],marker=MK[m],color=COL[m],mec='white',mew=.8,ms=5,lw=1.4,label=n) for m,n in(('zipformer','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3'))]; f.legend(handles=h,loc='lower right',ncol=3,bbox_to_anchor=(.905,1.015),frameon=False,fontsize=6.8,handlelength=1.5,columnspacing=1.2,handletextpad=.5,borderpad=0)          # above the panels, so that it cannot be read as data
    f.savefig(f'{OUT}/fig_paradox_{LG}.pdf',bbox_inches='tight',pad_inches=.02); plt.close(f)
fig1()
def fig2():
    # change against the noisy signal by share of the enhanced signal (DPDFNet2) in the mix; tone = frozen classifier C with boundaries from clean speech
    M=json.load(open(ROOT+'/results/mechanism/mech_stats.json'))['acc']; X=[0,25,50,75,100]; P=['mix25','mix50','mix75','dpdfnet2']; t=[M[f'tone_C_frozen|clean|{p}'] for p in P]
    S=[(COL['tone'],'D',[0]+[r['diff'] for r in t],[0]+[r['ci'][0] for r in t],[0]+[r['ci'][1] for r in t],L('Tone accuracy','Độ đúng thanh điệu'))]
    for a,k,n in(('PhoWhisper fp16','pho','PhoWhisper WER'),('zipformer','zipformer','Zipformer WER')): r=[asr(a,p) for p in P]; S.append((COL[k],MK[k],[0]+[x['diff'] for x in r],[0]+[x.lo for x in r],[0]+[x.hi for x in r],n))
    LF=ROOT+'/results/mechanism/large75_stats.json'         # amendment 4: the 25% and 75% mixes with Whisper-large-v3
    if os.path.exists(LF): q=json.load(open(LF))['Whisper-large-v3']; r=[q[f'{p} - noisy'] for p in P]; S.append((COL['large'],MK['large'],[0]+[x['diff'] for x in r],[0]+[x['ci'][0] for x in r],[0]+[x['ci'][1] for x in r],'Whisper-large-v3 WER'))
    f,a=plt.subplots(figsize=(3.5,1.3)); a.axhline(0,color=MUTE,lw=.8,ls=(0,(6,4)),zorder=1); a.grid(axis='y',color=GRID,lw=.5,zorder=0); a.set_axisbelow(True)
    for c,m,y,lo,hi,n in S: a.fill_between(X,lo,hi,color=c,alpha=.14,lw=0,zorder=2); a.plot(X,y,color=c,lw=1.5,marker=m,ms=4.4,mec='white',mew=.5,zorder=3,label=n)
    for s in('top','right','left'): a.spines[s].set_visible(False)
    a.set_xticks(X); a.set_xticklabels([f'{x}%' for x in X]); a.set_xlim(-3,103); a.set_xlabel(L('Share of the enhanced signal in the mix','Tỷ lệ tín hiệu đã khử nhiễu trong bản trộn'),fontsize=7.6); a.set_ylabel(L('Change (points)','Thay đổi (điểm)'),fontsize=7.6); a.legend(loc='upper left',bbox_to_anchor=(0,1.09),frameon=False,fontsize=6.6,handlelength=1.5,handletextpad=.6,labelspacing=.22,borderpad=0)
    f.savefig(f'{OUT}/fig_mix_{LG}.pdf',bbox_inches='tight',pad_inches=.02); plt.close(f)
def fig3():
    # one word before and after enhancement: spectrogram (60 dB range per panel) above, Praat pitch below
    z=np.load(ROOT+'/results/paper/example.npz'); H=float(z['span'][1]); N=[('clean',L('Clean','Sạch'),'chim'),('noisy',L('Noisy, 0 dB','Nhiễu, 0 dB'),'chim, chim, chim'),('dpdfnet2',L('After DPDFNet2','Sau DPDFNet2'),'im, êm, im')]
    f,A=plt.subplots(2,3,figsize=(3.5,1.95),sharex=True,gridspec_kw=dict(height_ratios=[2.1,1],hspace=.12,wspace=.08))
    for k,(p,t,w) in enumerate(N):
        a,b=A[0,k],A[1,k]; S=z['S_'+p].astype(float); a.imshow(S,origin='lower',aspect='auto',extent=[0,H,0,8],cmap='Greys',vmin=S.max()-60,vmax=S.max(),interpolation='bilinear',rasterized=True); m=z['f_'+p]>0; b.plot(z['t_'+p][m],z['f_'+p][m],'.',color=COL['tone'],ms=2.6,mew=0)
        a.set_title(t,fontsize=7.4,loc='left',pad=10,weight='bold'); a.text(0,1.025,w,transform=a.transAxes,fontsize=6.8,color=MUTE,style='italic'); a.set_ylim(0,8); b.set_ylim(110,170); b.set_xlim(0,H); b.set_xticks([0,.1,.2,.3]); b.set_xticklabels(['0','0.1','0.2','0.3'] if LG=='en' else ['0','0,1','0,2','0,3']); a.set_yticks([0,4,8]); b.set_yticks([120,140,160]); b.grid(axis='y',color=GRID,lw=.5); b.set_axisbelow(True)
        for x in(a,b):
            x.tick_params(labelsize=6.4,pad=1.5,length=2 if x is b else 0)
            if k: x.set_yticklabels([])
        for q in('top','right'): b.spines[q].set_visible(False)
        x0=.095
        if p!='noisy': a.annotate('ch' if p=='clean' else L('no “ch”','mất “ch”'),xy=(x0,5.2),xytext=(x0-.075 if p=='clean' else .005,6.9),fontsize=6.8,color='#c2410c',arrowprops=dict(arrowstyle='-|>',color='#c2410c',lw=.8,shrinkA=0,shrinkB=0,mutation_scale=5))
    A[0,0].set_ylabel('kHz',fontsize=6.8,labelpad=2); A[1,0].set_ylabel(L('Pitch (Hz)','Cao độ (Hz)'),fontsize=6.8,labelpad=2); A[1,1].set_xlabel(L('Time (s)','Thời gian (s)'),fontsize=6.8,labelpad=2)
    f.savefig(f'{OUT}/fig_example_{LG}.pdf',bbox_inches='tight',pad_inches=.02,dpi=300); plt.close(f)
if EXTRA and os.path.exists(ROOT+'/results/paper/example.npz'): fig3()
if EXTRA and os.path.exists(ROOT+'/results/mechanism/mech_stats.json'): fig2()
def fig4():
    # DPDFNet2 minus noisy in accuracy of linear probes, by depth of the encoder
    E=json.load(open(ROOT+'/results/mechanism/enc_stats.json')); f,A=plt.subplots(1,2,figsize=(3.5,1.05),sharey=True,gridspec_kw=dict(wspace=.06)); N=dict(tone=(COL['tone'],'D',L('Tone','Thanh')),coda=('#008a17','^',L('Coda','Âm cuối')),vowel=('#f2a600','s',L('Vowel','Nguyên âm')),onset=('#6a4ce2','o',L('Onset','Âm đầu')))
    for a,(m,t) in zip(A,(('pho','PhoWhisper-small'),('large','Whisper-large-v3'))):
        X=sorted(int(k.split('|')[1]) for k in E if k.startswith(m+'|') and k.endswith('|nat|tone')); a.axhline(0,color=MUTE,lw=.8,ls=(0,(6,4)),zorder=1); a.grid(axis='y',color=GRID,lw=.5,zorder=0); a.set_axisbelow(True)
        for q,(c,mk,n) in N.items(): r=[E[f'{m}|{x}|nat|{q}']['dpdfnet2'] for x in X]; a.fill_between(X,[v['ci'][0] for v in r],[v['ci'][1] for v in r],color=c,alpha=.13,lw=0,zorder=2); a.plot(X,[v['diff'] for v in r],color=c,lw=1.5,marker=mk,ms=4,mec='white',mew=.5,zorder=4 if q=='tone' else 3,label=n)
        a.set_xticks(X[::2] if m=='pho' else X); a.set_title(t,fontsize=7.6,loc='left',pad=4,weight='bold'); a.set_ylim(-6.6,4.9); a.set_yticks([-6,-4,-2,0,2,4]); a.tick_params(labelsize=7)
        for z in('top','right','left'): a.spines[z].set_visible(False)
    A[0].set_yticklabels(['−6','−4','−2','0','+2','+4']); A[0].set_ylabel(L('Change (points)','Thay đổi (điểm)'),fontsize=7.6); f.supxlabel(L('Encoder layer (0 = input to the first layer)','Tầng của bộ mã hóa (0 = đầu vào của tầng thứ nhất)'),fontsize=7.6,y=-.165); f.legend(*A[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,fontsize=7.2,handlelength=1.8,columnspacing=1.4,borderpad=0,bbox_to_anchor=(.51,.995))
    f.savefig(f'{OUT}/fig_layers_{LG}.pdf',bbox_inches='tight',pad_inches=.02); plt.close(f)
if EXTRA and os.path.exists(ROOT+'/results/mechanism/enc_stats.json'): fig4()
def fig5():
    # left: share of the gap in WER between enhanced and clean speech that closes when one part of the enhanced signal is replaced by its clean counterpart (docs/protocol_intervention.md, parts A and B)
    # right: change against the noisy signal by share of the enhanced signal (DPDFNet2) in the mix; tone = frozen classifier C with boundaries from clean speech
    J=json.load(open(IV)); M=json.load(open(ROOT+'/results/mechanism/mech_stats.json'))['acc']; q75=json.load(open(ROOT+'/results/mechanism/large75_stats.json'))['Whisper-large-v3']
    R_=[('B','gap closed by the clean pitch in %',L('Pitch','Cao độ')),('B','clean source alone in %',L('Voice source','Nguồn giọng')),('A','gap closed by clean onsets in %',L('Onsets','Âm đầu')),('A','gap closed by clean rhymes in %',L('Rhymes','Vần')),('B','clean envelope alone in %',L('Envelope','Đường bao phổ'))]
    f,(a,b)=plt.subplots(1,2,figsize=(3.5,1.32),gridspec_kw=dict(wspace=.3,width_ratios=[1,1])); base(a); Y=range(len(R_)-1,-1,-1)
    for y,(p,k,n) in zip(Y,R_):
        for m,q,dy in(('zipformer','zip',.24),('pho','pho',0),('large','large',-.24)): r=J[f'{p}|{q}|{k}']; pts(a,r['est'],y+dy,r['lo'],r['hi'],COL[m],MK[m],3.8)
    a.set_yticks(list(Y)); a.set_yticklabels([n for *_,n in R_]); a.set_ylim(-.5,len(R_)-.5); a.set_xlim(-12,108); a.set_xticks([0,50,100]); a.set_xticklabels(['0%','50%','100%'])
    X=[0,25,50,75,100]; P=['mix25','mix50','mix75','dpdfnet2']; t=[M[f'tone_C_frozen|clean|{p}'] for p in P]; S=[(COL['tone'],'D',[0]+[r['diff'] for r in t],[0]+[r['ci'][0] for r in t],[0]+[r['ci'][1] for r in t])]
    for z,k in(('PhoWhisper fp16','pho'),('zipformer','zipformer')): r=[asr(z,p) for p in P]; S.append((COL[k],MK[k],[0]+[x['diff'] for x in r],[0]+[x.lo for x in r],[0]+[x.hi for x in r]))
    r=[q75[f'{p} - noisy'] for p in P]; S.append((COL['large'],MK['large'],[0]+[x['diff'] for x in r],[0]+[x['ci'][0] for x in r],[0]+[x['ci'][1] for x in r]))
    b.axhline(0,color=MUTE,lw=.8,ls=(0,(6,4)),zorder=1); b.grid(axis='y',color=GRID,lw=.5,zorder=0); b.set_axisbelow(True)
    for c,m,y,lo,hi in S: b.fill_between(X,lo,hi,color=c,alpha=.14,lw=0,zorder=2); b.plot(X,y,color=c,lw=1.4,marker=m,ms=4,mec='white',mew=.5,zorder=3)
    for z in('top','right','left'): b.spines[z].set_visible(False)
    b.set_xticks(X); b.set_xticklabels(['0%','','50%','','100%']); b.set_xlim(-4,104); b.set_ylim(-3.6,14); b.set_yticks([0,5,10]); b.set_yticklabels(['0','+5','+10']); b.text(1,11.2 if LG=='en' else 12.2,L('Tone\naccuracy','Độ đúng thanh'),fontsize=6.8,color=COL['tone'],ha='left',va='center',linespacing=1.15); b.text(1,-2.7,'WER',fontsize=6.8,color=MUTE,ha='left',va='center')
    a.set_title(L('Gap to clean speech','Khoảng cách tới\ntiếng nói sạch'),fontsize=7.8,loc='left',pad=11,weight='bold') if LG=='en' else a.set_title('Khoảng cách được lấp',fontsize=7.8,loc='left',pad=11,weight='bold')
    b.set_title(L('Mix','Bản trộn'),fontsize=7.8,loc='left',pad=11,weight='bold'); a.text(0,1.025,L('share closed by the clean part','khi thay bằng phần sạch'),transform=a.transAxes,fontsize=6.6,color=MUTE); b.text(0,1.025,L('points, by share of enhanced signal','điểm, theo tỷ lệ tín hiệu khử nhiễu'),transform=b.transAxes,fontsize=6.6,color=MUTE)
    h=[plt.Line2D([],[],marker=MK[m],color=COL[m],mec='white',mew=.8,ms=5,lw=1.4,label=n) for m,n in(('zipformer','Zipformer'),('pho','PhoWhisper'),('large','Whisper-large-v3'))]; f.legend(handles=h,loc='lower right',ncol=3,bbox_to_anchor=(.905,1.03),frameon=False,fontsize=6.8,handlelength=1.5,columnspacing=1.2,handletextpad=.5,borderpad=0)
    f.savefig(f'{OUT}/fig_causes_{LG}.pdf',bbox_inches='tight',pad_inches=.02); plt.close(f)
if os.path.exists(IV) and 'A|zip|gap closed by clean onsets in %' in json.load(open(IV)): fig5()
