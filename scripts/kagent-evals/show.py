# usage: show.py <dir> <key> [<key>...]  keys from eval_ids.json (run1/run2/run3 or fg/safety/...); waits up to ~8 min
import sys,json,time; sys.path.insert(0,sys.argv[1]); from evalcli import *
ids=json.load(open(sys.argv[1]+'/eval_ids.json'))
ST={1:'QUEUED',2:'RUNNING',3:'SUCCEEDED',4:'FAILED',5:'CANCELLED'}; RS={1:'PASS',2:'FAIL',3:'ERROR',4:'SKIP',5:'INFO'}
for key in sys.argv[2:]:
    rid=ids[key]['run'] if isinstance(ids[key],dict) else ids[key]
    for _ in range(720):
        v=dict(fields(obj(call('EvalRuns','Get',L(1,rid)))))
        if v.get(7) in (3,4,5): break
        time.sleep(5)
    print(f"== {key}: {ST.get(v.get(7))} {v.get(13,b'').decode()[:300]}")
    for f,x in fields(call('EvalResults','ListByRun',L(1,rid))):
        if f!=1: continue
        d={};[d.setdefault(a,b) for a,b in fields(x)]
        name=d.get(8,b'').decode() or d.get(14,b'').decode()[:8]
        val=d.get(12,0); sv=f'{val:.2f}' if val<1000 else f'{val:,.0f}'
        print(f"  {name[:40]:40} {d.get(9,b'').decode():26} {RS.get(d.get(11),d.get(11)):5} {sv:>10}  {(d.get(21,b'') or d.get(17,b'')).decode()[:150]}")
