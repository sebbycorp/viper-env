import json,sys,uuid,struct,urllib.request,urllib.parse
API,TOK,SID=sys.argv[1:4]
tok=json.load(urllib.request.urlopen(urllib.request.Request(TOK,data=urllib.parse.urlencode({'grant_type':'client_credentials','client_id':'admin','client_secret':''}).encode())))['access_token']
def L(f,v):
    def vi(n):
        o=b''
        while True:
            b=n&0x7f;n>>=7
            if n:o+=bytes([b|0x80])
            else:return o+bytes([b])
    return vi(f<<3|2)+vi(len(v))+v
msg=L(1,SID.encode())+L(2,str(uuid.uuid4()).encode())
r=urllib.request.urlopen(urllib.request.Request(f'{API}/kagent.api.v1.ScheduledRunService/TriggerScheduledRun',data=b'\x00'+struct.pack('>I',len(msg))+msg,headers={'content-type':'application/grpc-web+proto','x-grpc-web':'1','authorization':'Bearer '+tok}))
d=r.read(); print('http',r.status,'grpc-status',r.headers.get('grpc-status'),r.headers.get('grpc-message'), d[-120:])
