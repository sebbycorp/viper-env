import sys,json; sys.path.insert(0,sys.argv[1]); from evalcli import *
ids=json.load(open(sys.argv[1]+'/eval_ids.json'))
def ev(name, threshold=None, timeout=0, **spec):
    if threshold is not None: spec['threshold']=threshold
    return L(3,name)+V(4,1)+L(5,enc_struct(spec))+(D(6,threshold) if threshold is not None else b'')+(V(7,timeout) if timeout else b'')
J=dict(judgeModelConfig='default-model-config',judgeModelConfigNamespace='kagent')
c1=[ev('tool_call_count_v1'),ev('inference_call_count_v1'),ev('token_usage_v1'),ev('invocation_duration_v1'),ev('hallucinations_v1',0.7,180,**J)]
c2=[ev('final_response_match_v2',0.7,180,**J),ev('tool_call_count_v1'),ev('invocation_duration_v1')]
for cfg,setid,evs in ((ids['cfg1'],ids['set1'],c1),(ids['cfg2'],ids['set2'],c2)):
    c=dict(fields(dict(fields(call('EvalConfigs','Get',L(1,cfg))))[1]))
    call('EvalConfigs','Update',L(1,cfg)+L(2,c[2])+L(3,c.get(3,b''))+L(4,setid)+b''.join(L(5,e) for e in evs)); print('updated',c[2].decode())
r=dict(fields(dict(fields(call('EvalRuns','Create',L(1,ids['cfg1'])+V(2,1)+L(3,enc_struct({'trace_ids':['1194ae91af2b24b43105a04012c15d02','b5c43065ae9b5687bb04db57a53aa44e']}))+L(4,ids['set1']))))[1]))
ids['run1']=r[1].decode(); json.dump(ids,open(sys.argv[1]+'/eval_ids.json','w')); print('run1',ids['run1'])
