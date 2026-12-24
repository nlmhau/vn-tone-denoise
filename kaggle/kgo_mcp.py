# push a private Kaggle script of the FIRST account through Kaggle's MCP server (www.kaggle.com, where the proxy adds that account's key). usage: kgo_mcp.py W name gpu|cpu source ...
#   source: a dataset slug or k:<notebook slug>, both of the first account. Internet is on, as with kgo.py. One call, no retries here: on an error the answer is printed.
import sys,json,time; from kmcp import tool
W,KN,gpu=sys.argv[1:4]; DS=sys.argv[4:]; u=open(W+'/kg/.user').read().strip(); say=lambda *x:print(time.strftime('%T',time.gmtime()),*x,flush=True)
req=dict(slug=f'{u}/vn-tone-{KN}',newTitle=f'vn-tone-{KN}',text=open(f'{W}/kg/{KN}/{KN}.py',encoding='utf-8').read(),language='python',kernelType='script',isPrivate=True,enableGpu=gpu=='gpu',enableInternet=True,
         datasetDataSources=[f'{u}/{d}' for d in DS if ':' not in d],kernelDataSources=[f'{u}/{d[2:]}' for d in DS if d.startswith('k:')],competitionDataSources=[],modelDataSources=[],categoryIds=[],kernelExecutionType=__import__('os').environ.get('VT_EXEC','SaveAndRunAll'))
if gpu=='gpu': req['machineShape']='NvidiaTeslaT4'
ok,x=tool('save_notebook',**req); say('save_notebook',KN,'| ok',ok,'| answer',' '.join((x if isinstance(x,str) else json.dumps(x)).split())[:700])
