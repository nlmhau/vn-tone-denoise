# download chosen output files of one notebook through Kaggle's MCP server, one after another. usage: kget_mcp.py W notebook regex
import sys,re,time,os,json,requests; from kmcp import tool; W,KN,PAT=sys.argv[1:4]; u=os.environ['KAGGLE_USERNAME']; o=f'{W}/kg/out_{KN}'; os.makedirs(o,exist_ok=True)
ok,x=tool('list_notebook_session_output',userName=u,kernelSlug='vn-tone-'+KN,pageSize=50,hasPageSize=True)
if not ok: raise SystemExit(f'list refused: {str(x)[:200]}')
d=json.loads(x) if isinstance(x,str) else x; got=0
for f in d['files']:
    n=f.get('fileName') or f.get('file_name')
    if not re.search(PAT,n) or '/' in n or n.startswith('.'): continue
    r=requests.get(f['url'],timeout=50); print(time.strftime('%T'),n,'http',r.status_code,len(r.content)//1024,'KB',flush=True)
    if r.status_code!=200: print(r.headers.get('Retry-After'),r.text[:150]); break
    open(f'{o}/{n}','wb').write(r.content); got+=1; time.sleep(1)
if d.get('log') and got: open(f'{o}/{KN}.log','w').write(d['log'] if isinstance(d['log'],str) else json.dumps(d['log']))
print('files saved',got)
