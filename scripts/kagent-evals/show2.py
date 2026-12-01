# show.py with retries: survives port-forward blips. usage: show2.py <dir> keys...
import sys,json,time; sys.path.insert(0,sys.argv[1]); import evalcli; from evalcli import *
def rcall(*a):
    for i in range(60):
        try: return call(*a)
        except Exception as e:
            print('retry',type(e).__name__,file=sys.stderr); evalcli._tok=None; time.sleep(10)
    raise SystemExit('gave up')
ids=json.load(open(sys.argv[1]+'/eval_ids.json'))
ST={1:'QUEUED',2:'RUNNING',3:'SUCCEEDED',4:'FAILED',5:'CANCELLED'}; RS={1:'PASS',2:'FAIL',3:'ERROR',4:'SKIP',5:'INFO'}
for key in sys.argv[2:]:
    rid=ids[key]['run'] if isinstance(ids[key],dict) else ids[key]
    while True:
        v=dict(fields(obj(rcall('EvalRuns','Get',L(1,rid)))))
        if v.get(7) in (3,4,5): break
        time.sleep(15)
    print(f"== {key}: {ST.get(v.get(7))} {v.get(13,b'').decode()[:300]}",flush=True)
    for f,x in fields(rcall('EvalResults','ListByRun',L(1,rid))):
        if f!=1: continue
        d={};[d.setdefault(a,b) for a,b in fields(x)]
        name=d.get(8,b'').decode() or d.get(14,b'').decode()[:8]
        val=d.get(12,0); sv=f'{val:.2f}' if val<1000 else f'{val:,.0f}'
        print(f"  {name[:40]:40} {d.get(9,b'').decode():26} {RS.get(d.get(11),d.get(11)):5} {sv:>10}  {(d.get(21,b'') or d.get(17,b'')).decode()[:150]}",flush=True)
