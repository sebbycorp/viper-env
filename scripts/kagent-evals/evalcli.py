import json,struct,urllib.request,urllib.parse
import os
API=os.environ.get('EVAL_API','http://127.0.0.1:28085/api'); TOKURL='http://127.0.0.1:28556/oauth/token'
_tok=None
def tok():
    global _tok
    if not _tok: _tok=json.load(urllib.request.urlopen(urllib.request.Request(TOKURL,data=urllib.parse.urlencode({'grant_type':'client_credentials','client_id':'admin','client_secret':''}).encode())))['access_token']
    return _tok
def vi(n):
    o=b''
    while True:
        b=n&0x7f;n>>=7
        if n:o+=bytes([b|0x80])
        else:return o+bytes([b])
def L(f,v): 
    if isinstance(v,str): v=v.encode()
    return vi(f<<3|2)+vi(len(v))+v
def V(f,n): return vi(f<<3)+vi(n)
def D(f,x): return vi(f<<3|1)+struct.pack('<d',x)
def rv(b,i):
    r=0;s=0
    while True:
        c=b[i];i+=1;r|=(c&0x7f)<<s;s+=7
        if not c&0x80: return r,i
def fields(b):
    i=0;out=[]
    while i<len(b):
        k,i=rv(b,i);f,w=k>>3,k&7
        if w==0: v,i=rv(b,i)
        elif w==2: l,i=rv(b,i);v=b[i:i+l];i+=l
        elif w==1: v=struct.unpack('<d',b[i:i+8])[0];i+=8
        else: v=b[i:i+4];i+=4
        out.append((f,v))
    return out
# google.protobuf.Struct / Value
def enc_value(x):
    if x is None: return V(1,0)
    if isinstance(x,bool): return V(4,int(x))
    if isinstance(x,(int,float)): return D(2,float(x))
    if isinstance(x,str): return L(3,x)
    if isinstance(x,dict): return L(5,enc_struct(x))
    if isinstance(x,list): return L(6,b''.join(L(1,enc_value(i)) for i in x))
def enc_struct(d): return b''.join(L(1,L(1,k)+L(2,enc_value(v))) for k,v in d.items())
def dec_value(b):
    for f,v in fields(b):
        if f==1: return None
        if f==2: return v
        if f==3: return v.decode()
        if f==4: return bool(v)
        if f==5: return dec_struct(v)
        if f==6: return [dec_value(x) for ff,x in fields(v) if ff==1]
def dec_struct(b):
    out={}
    for f,e in fields(b):
        d=dict(fields(e)); out[d[1].decode()]=dec_value(d.get(2,b''))
    return out
def call(svc,method,msg=b''):
    req=urllib.request.Request(f'{API}/rpc.evals.solo.io.{svc}/{method}',data=b'\x00'+struct.pack('>I',len(msg))+msg,headers={'content-type':'application/grpc-web+proto','x-grpc-web':'1','authorization':'Bearer '+tok()})
    r=urllib.request.urlopen(req); data=r.read(); msgs=[];trail=''
    i=0
    while i<len(data):
        fl=data[i];n=struct.unpack('>I',data[i+1:i+5])[0];p=data[i+5:i+5+n];i+=5+n
        if fl&0x80: trail=p.decode(errors='replace')
        else: msgs.append(p)
    st=r.headers.get('grpc-status') or ('0' if 'grpc-status: 0' in trail else trail)
    if st not in ('0',None) and 'grpc-status: 0' not in str(st): raise RuntimeError(f'{svc}/{method}: {r.headers.get("grpc-message")} {trail}')
    return msgs[0] if msgs else b''

# ---- higher-level helpers
def obj(r): return dict(fields(r))[1]
def oid(r): return dict(fields(obj(r)))[1].decode()
def evaluator(name, threshold=None, timeout=0, **spec):
    if threshold is not None: spec['threshold']=threshold
    return L(3,name)+V(4,1)+L(5,enc_struct(spec))+(D(6,threshold) if threshold is not None else b'')+(V(7,timeout) if timeout else b'')
JUDGE=dict(judgeModelConfig='default-model-config',judgeModelConfigNamespace='kagent')
def find_set(name):
    for f,v in fields(call('EvalSets','List',V(1,200))):
        if f==1:
            d={};[d.setdefault(a,b) for a,b in fields(v)]
            if d[2].decode()==name: return d[1].decode()
def make_config(name, desc, set_id, evs):
    c=oid(call('EvalConfigs','Create',L(1,name)+L(2,desc)+b''.join(L(3,e) for e in evs)))
    call('EvalConfigs','Update',L(1,c)+L(2,name)+L(3,desc)+L(4,set_id)+b''.join(L(5,e) for e in evs))
    return c
def replay(cfg, set_id, trace_ids):
    return oid(call('EvalRuns','Create',L(1,cfg)+V(2,1)+L(3,enc_struct({'trace_ids':list(trace_ids)}))+L(4,set_id)))
def find_config(name):
    for f,v in fields(call('EvalConfigs','List',V(1,200))):
        if f==1:
            d={};[d.setdefault(a,b) for a,b in fields(v)]
            if d[2].decode()==name: return d[1].decode()
def get_or_make_config(name,desc,set_id,evs): return find_config(name) or make_config(name,desc,set_id,evs)
