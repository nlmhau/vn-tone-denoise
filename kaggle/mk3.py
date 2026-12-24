# mk3.py W: prepares the copy for a third account. import3.py = the import script of the second account (57 temporary links, sizes, hashes) plus the two training scripts that are still in the queue;
# the helper notebook xfer3 (first account, private, CPU) only writes import3.py into its output, so that the third account needs one short link. Contains temporary links: never goes into the repository.
import sys,re,lzma,base64,hashlib,json; W=sys.argv[1]; K=W+'/kg/'
rd=lambda n:open(f'{K}{n}/{n}.py',encoding='utf-8').read(); L,F=rd('long2a'),rd('ftmx'); h=lambda s:hashlib.sha256(s.encode()).hexdigest()
pat=re.compile(r"os\.environ\.update\(VT_ARMS='[^)]*\)"); a,b=pat.search(L)[0],pat.search(F)[0]; assert L.count(a)==1 and L.replace(a,b)==F and a!=b
z=base64.b85encode(lzma.compress(L.encode(),preset=9)).decode(); imp=rd('bundle2')
top=f'''import lzma as _l,base64 as _b,hashlib as _h
_s=_l.decompress(_b.b85decode({z!r})).decode()
for _n,_e,_x in(('long2a.py',{a!r},{h(L)!r}),('ftmx.py',{b!r},{h(F)!r})):
    _t=_s.replace({a!r},_e); assert _h.sha256(_t.encode()).hexdigest()==_x; open('/kaggle/working/'+_n,'w',encoding='utf-8').write(_t); print(_n,len(_t),'ok',flush=True)
'''
I=top+imp; compile(I,'import3.py','exec'); hp=base64.b85encode(lzma.compress(I.encode(),preset=9)).decode()
S=f"import lzma,base64,hashlib\ns=lzma.decompress(base64.b85decode({hp!r})); assert hashlib.sha256(s).hexdigest()=={h(I)!r}; open('/kaggle/working/import3.py','wb').write(s); print('import3.py',len(s),'ok')\n"
compile(S,'xfer3.py','exec'); open(K+'xfer3/xfer3.py','w',encoding='utf-8').write(S); json.dump(dict(import3=h(I),long2a=h(L),ftmx=h(F),bytes=len(I.encode())),open(K+'xfer3/hashes.json','w')); print('import3.py',len(I),'characters | helper script',len(S),'| hashes',h(I)[:16],h(L)[:16],h(F)[:16])
