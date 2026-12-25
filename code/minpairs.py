# minimal pairs for part E of docs/protocol_intervention.md: which syllable does a Whisper-type recogniser prefer when only the tone, or only the onset, differs?
# candidates(): the competing syllables; Scorer: log-probability of every candidate at its place in the correct text, one decoder pass per sentence. No side effects at import.
import re,collections,unicodedata as u
from tcommon import sp,SYL,TM
from seglab import seg
def well_formed(w): b,t=sp(w); return bool(SYL.fullmatch(b)) and ((b[-1] not in 'cpt' and not b.endswith('ch')) or t in('sắc','nặng'))
def forms(w):
    """both ways of placing the tone mark in an open syllable with oa, oe, uy (hòa, hoà)"""
    d=u.normalize('NFD',w); mk=[c for c in d if c in TM]; b=u.normalize('NFC',''.join(c for c in d if c not in TM)); m=re.search('(oa|oe|uy)$',b)
    if not mk or not m or b.startswith('qu'): return [w]
    return list(dict.fromkeys([w]+[u.normalize('NFC',b[:k+1]+mk[0]+b[k+1:]) for k in(m.start(),m.start()+1)]))
def lexicon(texts):
    """(onset, vowel, coda, tone) -> most frequent spelling among the well-formed syllables of the texts"""
    n=collections.Counter(w for t in texts for w in t.split() if well_formed(w)); L={}
    for w,_ in sorted(n.items(),key=lambda q:(-q[1],q[0])): b,t=sp(w); L.setdefault(seg(b)+(t,),w)
    return L
def candidates(words,L):
    """for every word: None, or dict(tone=[...], onset=[...]) with the competing syllables. d and gi sound alike and never compete"""
    out=[]; by_t=collections.defaultdict(list); by_o=collections.defaultdict(list)
    for (a,v,k,t),w in L.items(): by_t[a,v,k].append((t,w)); by_o[v,k,t].append((a,w))
    for w in words:
        if not well_formed(w): out.append(None); continue
        b,t=sp(w); a,v,k=seg(b); out.append(dict(tone=[x for s,x in sorted(by_t[a,v,k]) if s!=t],onset=[x for s,x in sorted(by_o[v,k,t]) if s!=a and {s,a}!={'d','gi'}]))
    return out
class Scorer:
    """teacher-forced decoder with every candidate attached to the correct text: candidate tokens see the correct words to their left and themselves, nothing else"""
    def __init__(s,model,tokenizer,language='vi'):
        import torch; s.t=torch; s.m=model; s.k=tokenizer; s.dev=model.device; s.pre=[tokenizer.convert_tokens_to_ids(x) for x in('<|startoftranscript|>',f'<|{language}|>','<|transcribe|>','<|notimestamps|>')]; s.stop=s.tok('.')[0]
    def tok(s,x): return s.k(x,add_special_tokens=False).input_ids
    def layout(s,words,cands):
        sw=lambda j,w: s.tok(w if j==0 else ' '+w); T=[sw(j,w) for j,w in enumerate(words)]; st=[len(s.pre)]
        for q in T: st.append(st[-1]+len(q))
        ids=s.pre+sum(T,[]); n0=len(ids); pos=list(range(n0)); par=[None]*n0; rows=[];src=[];tgt=[];seg_=[]                                  # rows: (word, kind, candidate number; -1 = the correct syllable, form)
        def path(j,w,own):
            end=T[j+1][0] if j+1<len(words) else s.stop; q=sw(j,w)
            if own: at=list(range(st[j],st[j+1]))
            else:
                at=[]
                for a,x in enumerate(q): ids.append(x); pos.append(st[j]+a); par.append((st[j],at[0] if at else len(ids)-1)); at.append(len(ids)-1)
            for a,b in zip([st[j]-1]+at,q+[end]): src.append(a); tgt.append(b); seg_.append(len(rows))
        for j,c in enumerate(cands):
            if c is None: continue
            for k,kind in enumerate(('tone','onset')):
                if not c[kind]: continue
                for n,w in enumerate([words[j]]+c[kind]):
                    for f,x in enumerate(forms(w)): path(j,x,n==0 and f==0); rows.append((j,k,n-1,f))
        N=len(ids); M=s.t.zeros(N,N,dtype=s.t.bool); M[:n0,:n0]=s.t.ones(n0,n0,dtype=s.t.bool).tril()
        for a in range(n0,N): b,f=par[a]; M[a,:b]=True; M[a,f:a+1]=True
        return dict(ids=ids,pos=pos,mask=M,rows=rows,src=src,tgt=tgt,seg=seg_,n0=n0)
    def att(s,a,q,k,mask):
        B,L,d=q.shape; h=a.num_heads; f=lambda t:t.view(B,-1,h,d//h).transpose(1,2); y=s.t.nn.functional.scaled_dot_product_attention(f(a.q_proj(q)),f(a.k_proj(k)),f(a.v_proj(k)),attn_mask=mask); return a.out_proj(y.transpose(1,2).reshape(B,L,d))
    def hidden(s,G,H):
        D=s.m.model.decoder; t=s.t; x=(D.embed_tokens(t.tensor(G['ids'],device=s.dev))+D.embed_positions.weight[t.tensor(G['pos'],device=s.dev)])[None].expand(len(H),-1,-1); mask=G['mask'].to(s.dev)
        for l in D.layers:
            x=x+s.att(l.self_attn,*[l.self_attn_layer_norm(x)]*2,mask); x=x+s.att(l.encoder_attn,l.encoder_attn_layer_norm(x),H,None); x=x+l.fc2(t.nn.functional.gelu(l.fc1(l.final_layer_norm(x))))
        return D.layer_norm(x)
    def scores(s,G,H):
        """H: encoder states (signals, frames, width) -> log-probabilities (signals, rows)"""
        t=s.t; x=s.hidden(G,H); src=t.tensor(G['src'],device=s.dev); tgt=t.tensor(G['tgt'],device=s.dev); sg=t.tensor(G['seg'],device=s.dev); o=[]; us,inv=t.unique(src,return_inverse=True)
        for h in x: lp=t.log_softmax(s.m.proj_out(h[us]).float(),1); o.append(t.zeros(len(G['rows']),device=s.dev).index_add_(0,sg,lp[inv,tgt]))
        return t.stack(o)
