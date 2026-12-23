import sys,os; from kapi import api; W,name=sys.argv[1:3]; a,u=api(); s=a.kernels_status(f'{u}/vn-tone-{name}'); print('STATUS',s.status,getattr(s,'failure_message','') or '')
if len(sys.argv)>3: os.makedirs(f'{W}/kg/out_{name}',exist_ok=True); a.kernels_output(f'{u}/vn-tone-{name}',path=f'{W}/kg/out_{name}',force=True,quiet=True)
