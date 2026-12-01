import json,sys,struct,urllib.request,urllib.parse
API,TOK,RID=sys.argv[1:4]
tok=json.load(urllib.request.urlopen(urllib.request.Request(TOK,data=urllib.parse.urlencode({'grant_type':'client_credentials','client_id':'admin','client_secret':''}).encode())))['access_token']
msg=bytes([0x0a,len(RID)])+RID.encode()
r=urllib.request.urlopen(urllib.request.Request(f'{API}/kagent.api.v1.ScheduledRunService/DeleteScheduledRun',data=b'\x00'+struct.pack('>I',len(msg))+msg,headers={'content-type':'application/grpc-web+proto','x-grpc-web':'1','authorization':'Bearer '+tok}))
d=r.read(); print(r.headers.get('grpc-status'), d[-60:])
