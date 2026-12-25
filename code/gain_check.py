# What differs between DPDFNet2 and "its gain applied to the noisy signal" (gEA of part S, docs/protocol_intervention.md)? The gain is kept above -50 dB and the phase is that of the noisy signal; how much is the one, how much the other?
# usage: gain_check.py <work dir with kg/audio/part*.npz> <repo root>     writes results/intervention/gain_check.json (every tenth sentence, four conditions, about a minute)
import sys,glob,json,os,numpy as np; W,R=sys.argv[1:3]; sys.path.insert(0,R+'/code'); import ivlib as L
O=[]; n16=lambda x:x.astype('float32')/32768 if x.dtype==np.int16 else x.astype('float32')
for f in sorted(glob.glob(W+'/kg/audio/part*.npz')):
    z=np.load(f,allow_pickle=False)
    for k in z.files:
        i,c=k.split('|')
        if not c.endswith('_noisy') or int(i)%10: continue
        n,e=n16(z[k]),n16(z[k.replace('_noisy','_dpdfnet2')]); m=min(len(n),len(e)); N,E=L.stft(n[:m]),L.stft(e[:m]); b,h=L.gain_split(N,E); g=b+h; P=np.abs(E)**2; w=P/P.sum(); d=np.degrees(np.abs(np.angle(E*np.conj(N)))); y=L.gain_apply(N,m,g); t=P.sum()
        O.append((c.split('_')[0],(g<=-49.9).mean(),(P*(g<=-49.9)).sum()/t,(w*d).sum(),(w*(d>45)).sum(),np.sqrt(((np.abs(L.stft(y))-np.abs(E))**2).sum()/t),10*np.log10((y**2).sum()/(e**2).sum())))
K=['share of bins where the gain is held at -50 dB','share of the energy of the enhanced signal in these bins','mean change of phase in degrees, weighted by energy','share of the energy with a change of phase above 45 degrees','relative error of the magnitudes after overlap-add','level against DPDFNet2 in dB']
J={'clips':len(O)}; [J.__setitem__(s,{k:float(np.mean([o[j+1] for o in O if s in('all',o[0])])) for j,k in enumerate(K)}) for s in('all','env','babble')]
json.dump(J,open(R+'/results/intervention/gain_check.json','w'),indent=1); print(json.dumps(J,indent=1))
