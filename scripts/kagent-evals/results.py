import sys,json,time; sys.path.insert(0,sys.argv[1]); from evalcli import *
ids=json.load(open(sys.argv[1]+'/eval_ids.json'))
ST={1:'QUEUED',2:'RUNNING',3:'SUCCEEDED',4:'FAILED',5:'CANCELLED'}; RS={1:'PASS',2:'FAIL',3:'ERROR',4:'SKIP',5:'INFO'}
for _ in range(int(sys.argv[2]) if len(sys.argv)>2 else 60):
    st={k:dict(fields(dict(fields(call('EvalRuns','Get',L(1,ids[k]))))[1])) for k in ('run1','run2')}
    if all(v.get(7) in (3,4,5) for v in st.values()): break
    time.sleep(5)
for k,v in st.items():
    print(f"== {k} {ST.get(v.get(7))} {v.get(13,b'').decode()[:300]}")
    r=call('EvalResults','ListByRun',L(1,ids[k]))
    for f,x in fields(r):
        if f!=1: continue
        d={};[d.setdefault(a,b) for a,b in fields(x)]
        print(f"  {d.get(8,b'').decode()[:34]:34} {d.get(9,b'').decode():24} {RS.get(d.get(11),d.get(11)):5} score={d.get(12,0):.2f} {d.get(25,b'').decode()} trace={d.get(14,b'').decode()[:8]} {(d.get(21,b'') or d.get(17,b'')).decode()[:160]}")
