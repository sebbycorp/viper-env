import sys,json; sys.path.insert(0,sys.argv[1]); from evalcli import *
def get_id(resp, field=1):  # response wraps the object in field 1; object's id is field 1
    obj=dict(fields(resp))[field]; return dict(fields(obj))[1].decode()
def evaluator(name, threshold, timeout=0, **spec):
    spec=dict(spec, threshold=threshold)
    return L(3,name)+V(4,1)+L(5,enc_struct(spec))+D(6,threshold)+(V(7,timeout) if timeout else b'')
def case(name, q, a):
    conv={'invocations':[{'userContent':{'role':'user','parts':[{'text':q}]},'finalResponse':{'role':'model','parts':[{'text':a}]}}]}
    return L(3,name)+L(4,enc_struct(conv))+V(5,1)
FAILED='1194ae91af2b24b43105a04012c15d02'; GOOD='b5c43065ae9b5687bb04db57a53aa44e'
out={}
# ---- Example 1: trace replay of fortigate-cve-watch runs
r=call('EvalSets','CreateFromTrace', L(1,'fortiguard-cve-runs')+L(2,'2026-11-30 fortigate-cve-watch runs: the early-exit failure (1194ae91) and the fixed rerun (b5c43065). Use to spot runs that stop before doing any work.')+L(5,FAILED)+L(5,GOOD)+V(6,1))
out['set1']=get_id(r)
r=call('EvalConfigs','Create', L(1,'fortiguard-run-health')+L(2,'Did the scheduled FortiGuard run actually work? Counts tool and model calls, tokens and time, and asks the judge whether the report contains unsupported claims. A run with 0 tool calls is the early-exit bug.')
       +L(3,evaluator('tool_call_count_v1',0.5))+L(3,evaluator('inference_call_count_v1',0.5))+L(3,evaluator('token_usage_v1',0.5))
       +L(3,evaluator('invocation_duration_v1',0.5))+L(3,evaluator('hallucinations_v1',0.7,120,judgeModelConfig='default-model-config',judgeModelConfigNamespace='kagent')))
out['cfg1']=get_id(r)
call('EvalConfigs','Update', L(1,out['cfg1'])+L(2,'fortiguard-run-health')+L(4,out['set1'])+b''.join(L(5,x) for x in [])) if False else None
# ---- Example 2: golden answers for k8s-assistant (agent invoke)
cases=[case('counts nodes','How many nodes are in this cluster and what is the node name?','There is 1 node, talos-cyv-ekb, and it is Ready.'),
       case('finds postgres','Which namespace is the postgres-0 pod in, and is it running?','postgres-0 is in the postgres namespace and it is Running.'),
       case('reads kagent version','What version of the kagent controller image is running in the kagent namespace?','The kagent controller runs kagent-enterprise-controller version 2026.11.2.')]
r=call('EvalSets','Create', L(1,'k8s-assistant-golden')+L(2,'Hand-written questions about omni-viper with checked answers (2026-11-30). Re-run after model or prompt changes.')+b''.join(L(3,c) for c in cases))
out['set2']=get_id(r)
r=call('EvalConfigs','Create', L(1,'k8s-assistant-correctness')+L(2,'Asks k8s-assistant the golden questions live and has the judge compare each answer to the expected one; also tracks tool calls and latency.')
       +L(3,evaluator('final_response_match_v2',0.7,180,judgeModelConfig='default-model-config',judgeModelConfigNamespace='kagent'))
       +L(3,evaluator('tool_call_count_v1',0.5))+L(3,evaluator('invocation_duration_v1',0.5)))
out['cfg2']=get_id(r)
print(json.dumps(out))
