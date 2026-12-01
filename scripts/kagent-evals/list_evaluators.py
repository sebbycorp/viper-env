import sys; sys.path.insert(0,sys.argv[1]); from evalcli import *
r=call('Evaluators','List')
for f,v in fields(r):
    if f!=1: continue
    d={}; 
    for ff,vv in fields(v): d.setdefault(ff,vv)
    md=dec_struct(d[6]) if 6 in d else {}
    flags=[n for n,k in (('evalset',11),('llm',12),('gcp',13),('rubrics',14)) if d.get(k)]
    print(f"{d[2].decode():32} cat={d.get(10,b'').decode():12} needs={flags} working={bool(d.get(15))}\n    {d.get(9,b'').decode()[:200]}\n    meta={json.dumps(md)[:400]}")
