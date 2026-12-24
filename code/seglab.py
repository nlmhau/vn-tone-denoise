# segment labels of a Vietnamese syllable written without its tone mark (output of tcommon.sp): onset, vowel (nucleus with glides), coda
import re
_ON=re.compile(r'^(ngh|ng|nh|ch|gh|gi|kh|ph|qu|th|tr|[bcdđghklmnpqrstvx])?(.*)$'); _CO=re.compile(r'(ng|nh|ch|[cmnpt])$')
_OM={'k':'c','q':'c','qu':'c','gh':'g','ngh':'ng'}
def seg(b):
    o,r=_ON.match(b).groups(); o=o or ''
    if o=='gi': r='i'+r if r[:1] in('','ê') else r          # gì, giếng
    k=_CO.search(r); k=k.group(1) if k else ''; v=r[:len(r)-len(k)] if k else r
    if o=='qu': v=('o' if v[:1] in('a','ă','e') else 'u')+v  # the glide written in "qu" belongs to the rime
    if v in('y','yê','yêu'): v='i'+v[1:]
    if v=='ui' and o=='qu': v='uy'
    if not k: v={'ia':'iê','ya':'iê','ua':'uô','ưa':'ươ','uya':'uyê'}.get(v,v) if o!='qu' else v
    return _OM.get(o,o),v,k
