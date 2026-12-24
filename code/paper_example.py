# Spectrogram and pitch of one word, the data behind fig. "example" (an illustration chosen by hand, not a statistic). Needs the test audio (not in the repository).
# usage: paper_example.py <repo root> <folder with part*.npz> <meta.json>   -> results/paper/example.npz
import sys,json,numpy as np,parselmouth as pm; R,AU,ME=sys.argv[1:4]; I,C,J=90,'env_0',6; M=json.load(open(ME)); a,b,_=M['syl'][str(I)][J]; z=np.load(f'{AU}/part{I//50}.npz'); t0,t1=1.60,1.97; O=dict(sent=np.array(M['txt'][I]),word=np.array(M['txt'][I].split()[J]),bounds=np.array([a-t0,b-t0]),span=np.array([0,t1-t0]))
for n,p in(('clean','none_99_clean'),('noisy',C+'_noisy'),('dpdfnet2',C+'_dpdfnet2')):
    x=z[f'{I}|{p}'].astype('float32')/32767; w=320; h=32; k=np.arange(int(t0*16000),int(t1*16000),h); y=np.pad(x,(w,w)); S=np.stack([20*np.log10(np.abs(np.fft.rfft(y[s+w-w//2:s+w+w//2]*np.hanning(w),1024))+1e-4) for s in k],1)
    P=pm.Sound(x.astype(float),16000).to_pitch(time_step=.005,pitch_floor=75,pitch_ceiling=500); F=P.selected_array['frequency']; T=P.xs(); m=(T>t0)&(T<t1); O.update({'S_'+n:S.astype('float16'),'t_'+n:(T[m]-t0).astype('float32'),'f_'+n:F[m].astype('float32')})
np.savez_compressed(R+'/results/paper/example.npz',**O); print({k:v.shape for k,v in O.items()},O['sent'],O['word'],O['bounds'])
