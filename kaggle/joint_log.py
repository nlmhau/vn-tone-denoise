# joint_log.py <notebook log> <out>: keeps the lines of the training script (times, losses, counts), nothing about the account
import sys,json,re
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
try: L=[x['data'] for x in json.loads(s)]
except Exception: L=[s]
o=[x[:600] for x in ''.join(L).split('\n') if re.match(r'\[\d\d:\d\d:\d\d (gpu|cpu)\d\]|\[ *\d+s\] (exit|packed|pieces|gate|files|audio)',x)]
open(sys.argv[2],'w',encoding='utf-8').write('\n'.join(o)+'\n'); print(sys.argv[2],len(o),'lines')
