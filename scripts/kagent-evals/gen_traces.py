# usage: gen_traces.py <dir> <agent> <prompts.json>  -> prints JSON list of {prompt, trace_id, state}
# Runs each prompt once via a paused one-off schedule (kagent ScheduledRunService), waits, finds the trace in
# ClickHouse by conversation id, then deletes the schedule. Needs a port-forward to controller 28083/28556.
import json,sys,uuid,struct,time,subprocess,urllib.request
sys.path.insert(0,sys.argv[1]); from evalcli import vi,L,V,fields,tok
AGENT=sys.argv[2]; PROMPTS=json.load(open(sys.argv[3])); API='http://127.0.0.1:28083'; CTX='maniak-omni-viper'
def sched(m,msg):
    r=urllib.request.urlopen(urllib.request.Request(f'{API}/kagent.api.v1.ScheduledRunService/{m}',data=b'\x00'+struct.pack('>I',len(msg))+msg,headers={'content-type':'application/grpc-web+proto','x-grpc-web':'1','authorization':'Bearer '+tok()}))
    d=r.read(); n=struct.unpack('>I',d[1:5])[0]; return d[5:5+n] if not d[0]&0x80 else b''
def sh(*a): return subprocess.run(['kubectl','--context',CTX,*a],capture_output=True,text=True).stdout.strip()
def psql(q): return sh('-n','postgres','exec','postgres-0','--','psql','-U','postgres','-d','kagent','-At','-c',q)
def ch(q): return sh('-n','kagent','exec','kagent-clickhouse-shard0-0','--','clickhouse-client','-q',q)
runs=[]
for i,p in enumerate(PROMPTS):
    cfg=L(1,f'eval-{AGENT}-{uuid.uuid4().hex[:6]}')+L(2,'0 0 1 1 *')+L(3,'America/Toronto')+L(4,p)+V(5,1)+L(6,vi(1<<3)+vi(900))
    resp=sched('CreateScheduledRun',L(5,L(1,'kagent')+L(2,AGENT))+L(3,str(uuid.uuid4()))+L(4,cfg))
    rid=dict(fields(dict(fields(resp))[1]))[1].decode(); sched('TriggerScheduledRun',L(1,rid)+L(2,str(uuid.uuid4()))); runs.append((p,rid))
out=[]
for p,rid in runs:
    for _ in range(200):
        row=psql(f"select state||'|'||coalesce(session_id::text,'') from kagent.scheduled_run_execution where scheduled_run_id='{rid}'")
        if row and not row.startswith(('SCHEDULED_RUN_EXECUTION_STATE_RUNNING','SCHEDULED_RUN_EXECUTION_STATE_PENDING')): break
        time.sleep(5)
    st,sid=row.split('|')
    tr=''
    for _ in range(24):
        tr=ch(f"select TraceId from kagent.kagent_chat_spans where ConversationId='{sid}' group by TraceId order by min(Timestamp) desc limit 1")
        if tr: break
        time.sleep(5)
    sched('DeleteScheduledRun',L(1,rid))
    out.append({'prompt':p,'trace_id':tr,'state':st.replace('SCHEDULED_RUN_EXECUTION_STATE_','')})
print(json.dumps(out))
