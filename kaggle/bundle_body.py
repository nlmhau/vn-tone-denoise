# Copies the inputs that the training script of amendments 3, 8 and 9 reads into one output, so that a second account of the project team needs access to one notebook only.
# Inputs: datasets vn-tone-audio500, vn-tone-phowhisper-small; notebook outputs vn-tone-tonecnn, vn-tone-mech, vn-tone-jmix0..3. Nothing is changed: plain copies, sizes and hashes are listed.
import os,glob,shutil,json,time,hashlib,fnmatch
IN='/kaggle/input'; OUT='/kaggle/working'; t0=time.time(); say=lambda *a:print(f'[{time.time()-t0:6.0f}s]',*a,flush=True)
A=sorted(f for f in glob.glob(IN+'/**/*',recursive=True) if os.path.isfile(f)); say('files in the inputs',len(A))
pho={os.path.dirname(f) for f in A if os.path.basename(f)=='preprocessor_config.json' and os.path.exists(os.path.dirname(f)+'/model.safetensors')}; assert len(pho)>=1,pho; say('PhoWhisper folders',len(pho))
PAT=('mix_*.npz','enh_*.npz','part*.npz','model_?_cw0_w128.pt','tone_B_nat.pt','mech_models.zip')
K=[f for f in A if any(fnmatch.fnmatch(os.path.basename(f),p) for p in PAT) or os.path.dirname(f) in pho]
n={p:sum(fnmatch.fnmatch(os.path.basename(f),p) for f in K) for p in PAT}; say('chosen',len(K),n); assert n['mix_*.npz']==16 and n['enh_*.npz']==16 and n['part*.npz']==10 and n['model_?_cw0_w128.pt']==3 and (n['tone_B_nat.pt'] or n['mech_models.zip'])
B=[os.path.basename(f) for f in K if os.path.dirname(f) not in pho]; say('file names that occur twice (the reading script takes the first in sorted order, the layout is kept):',sorted({x for x in B if B.count(x)>1}))
L=[]; tot=0
for f in K:
    r=os.path.relpath(f,IN); o=os.path.join(OUT,r); os.makedirs(os.path.dirname(o),exist_ok=True); shutil.copyfile(f,o); z=os.path.getsize(o); assert z==os.path.getsize(f); tot+=z
    h=hashlib.sha256()
    with open(o,'rb') as q:
        for b in iter(lambda:q.read(1<<24),b''): h.update(b)
    L.append(dict(file=r,bytes=z,sha16=h.hexdigest()[:16])); say(r,z//2**20,'MB',h.hexdigest()[:16])
json.dump(L,open(OUT+'/bundle_files.json','w'),indent=0); say('BUNDLE OK',len(L),'files',round(tot/2**30,2),'GB')
