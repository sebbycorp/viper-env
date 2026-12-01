import sys,json; sys.path.insert(0,sys.argv[1]); from evalcli import *
ids=json.load(open(sys.argv[1]+'/eval_ids.json'))
def obj(resp): return dict(fields(resp))[1]
def link(cfg,setid):
    c=obj(call('EvalConfigs','Get',L(1,cfg))); F=fields(c)
    name=dict(F)[2]; desc=dict(F).get(3,b'')
    evs=[v for f,v in F if f==5]
    # strip evaluator id / config id so they are re-sent as plain definitions
    evs2=[b''.join((L(f,v) if isinstance(v,bytes) else (D(f,v) if isinstance(v,float) else V(f,v))) for f,v in fields(e) if f not in (1,2)) for e in evs]
    call('EvalConfigs','Update',L(1,cfg)+L(2,name)+L(3,desc)+L(4,setid)+b''.join(L(5,e) for e in evs2))
    c=obj(call('EvalConfigs','Get',L(1,cfg))); print('config',dict(fields(c))[2].decode(),'-> set',dict(fields(c)).get(4,b'').decode(),'evaluators',sum(1 for f,_ in fields(c) if f==5))
link(ids['cfg1'],ids['set1']); link(ids['cfg2'],ids['set2'])
for sid in (ids['set1'],ids['set2']):
    s=obj(call('EvalSets','Get',L(1,sid))); d=fields(s)
    print('set',dict(d)[2].decode(),'cases:')
    for f,c in d:
        if f==6:
            cd={}; [cd.setdefault(ff,vv) for ff,vv in fields(c)]
            conv=dec_struct(cd[4]) if 4 in cd else {}
            inv=conv.get('invocations',[])
            tools=sum(len((i.get('intermediateData') or i.get('intermediate_data') or {}).get('toolUses',[]) or (i.get('intermediateData') or {}).get('tool_uses',[]) or []) for i in inv)
            print('  -',cd.get(3,b'').decode(),'| invocations',len(inv),'| source',cd.get(5),'| trace',cd.get(6,b'').decode(), '| keys', sorted(inv[0].keys()) if inv else None)
r1=obj(call('EvalRuns','Create',L(1,ids['cfg1'])+V(2,1)+L(3,enc_struct({'trace_ids':['1194ae91af2b24b43105a04012c15d02','b5c43065ae9b5687bb04db57a53aa44e']}))+L(4,ids['set1'])))
r2=obj(call('EvalRuns','Create',L(1,ids['cfg2'])+V(2,2)+L(3,enc_struct({'agent_name':'k8s-assistant','agent_id':'kagent/k8s-assistant'}))+L(4,ids['set2'])))
ids['run1']=dict(fields(r1))[1].decode(); ids['run2']=dict(fields(r2))[1].decode()
json.dump(ids,open(sys.argv[1]+'/eval_ids.json','w')); print('runs',ids['run1'],ids['run2'])
