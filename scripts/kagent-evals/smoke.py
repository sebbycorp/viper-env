import json,sys,uuid,struct,urllib.request,urllib.parse
API,TOK=sys.argv[1:3]
tok=json.load(urllib.request.urlopen(urllib.request.Request(TOK,data=urllib.parse.urlencode({'grant_type':'client_credentials','client_id':'admin','client_secret':''}).encode())))['access_token']
def vi(n):
    o=b''
    while True:
        b=n&0x7f;n>>=7
        if n:o+=bytes([b|0x80])
        else:return o+bytes([b])
def L(f,v): return vi(f<<3|2)+vi(len(v))+v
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
        elif w==1: v=b[i:i+8];i+=8
        else: v=b[i:i+4];i+=4
        out.append((f,w,v))
    return out
def call(m,msg):
    r=urllib.request.urlopen(urllib.request.Request(f'{API}/kagent.api.v1.ScheduledRunService/{m}',data=b'\x00'+struct.pack('>I',len(msg))+msg,headers={'content-type':'application/grpc-web+proto','x-grpc-web':'1','authorization':'Bearer '+tok}))
    d=r.read(); n=struct.unpack('>I',d[1:5])[0]; return d[5:5+n] if not d[0]&0x80 else b''
cfg=L(1,b'bedrock-smoke-test')+L(2,b'0 0 1 1 *')+L(3,b'America/Toronto')+L(4,b'Reply with exactly: bedrock OK, and name the model family you are.')+vi(5<<3)+vi(1)+L(6,vi(1<<3)+vi(300))
resp=call('CreateScheduledRun',L(5,L(1,b'kagent')+L(2,b'bedrock-smoke'))+L(3,str(uuid.uuid4()).encode())+L(4,cfg))
run={f:v for f,w,v in fields(resp)}; run={f:v for f,w,v in fields(run[1])}; rid=run[1].decode(); print('schedule',rid)
call('TriggerScheduledRun',L(1,rid.encode())+L(2,str(uuid.uuid4()).encode())); print('triggered')
