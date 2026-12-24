# single stream over MCP: one status question every 90 s, then download matching files. usage: kwait_mcp.py W notebook regex
import os,sys,time,re,subprocess; from kmcp import tool; W,KN,PAT=sys.argv[1:4]; u=os.environ['KAGGLE_USERNAME']; last=''
while True:
    try: ok,x=tool('get_notebook_session_status',userName=u,kernelSlug='vn-tone-'+KN); s=(re.search(r'"status":\s*"(\w+)"',str(x)) or re.search(r'(.{0,120})',str(x).replace('\n',' '))).group(1)
    except Exception as e: s='call failed '+type(e).__name__
    if s!=last: print(time.strftime('%T'),KN,s,flush=True); last=s
    if s in('COMPLETE','ERROR') or 'CANCEL' in s: break
    time.sleep(90)
time.sleep(5); subprocess.run([sys.executable,'kget_mcp.py',W,KN,PAT])
