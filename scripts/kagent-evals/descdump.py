import re,base64,sys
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
        out.append((f,v))
    return out
T={1:'double',2:'float',3:'int64',4:'uint64',5:'int32',8:'bool',9:'string',12:'bytes',13:'uint32',14:'enum',11:'msg'}
def msg(b,ind=''):
    F=fields(b); name=[v for f,v in F if f==1][0].decode(); print(f'{ind}message {name} {{')
    for f,v in F:
        if f==2:
            d=dict(); 
            for ff,vv in fields(v): d.setdefault(ff,vv)
            lab='repeated ' if d.get(4)==3 else ''
            ty=d.get(6,b'').decode() or T.get(d.get(5),d.get(5))
            print(f'{ind}  {lab}{ty} {d[1].decode()} = {d[3]};' + (f'  // oneof#{d[9]}' if 9 in d else ''))
        elif f==3: msg(v,ind+'  ')
        elif f==4:
            E=fields(v); print(f'{ind}  enum {E[0][1].decode()} {{ '+', '.join(dict(fields(x))[1].decode()+'='+str(dict(fields(x)).get(2,0)) for f2,x in E if f2==2)+' }')
        elif f==8: print(f'{ind}  oneof {dict(fields(v))[1].decode()}')
    print(f'{ind}}}')
s=open(sys.argv[1]).read()
for m in re.finditer(r'`([A-Za-z0-9+/=]{200,})`|"([A-Za-z0-9+/=]{200,})"',s):
    b=m.group(1) or m.group(2)
    try: d=base64.b64decode(b+'='*(-len(b)%4))
    except Exception: continue
    F=fields(d) if d[:1]==b'\n' else []
    if not F or F[0][0]!=1: continue
    fn=F[0][1].decode(errors='replace')
    if sys.argv[2] not in fn: continue
    print('// file',fn, 'package', [v.decode() for f,v in F if f==2])
    for f,v in F:
        if f==4: msg(v)
        elif f==5:
            E=fields(v); print('enum',E[0][1].decode(),'{', ', '.join(dict(fields(x))[1].decode()+'='+str(dict(fields(x)).get(2,0)) for f2,x in E if f2==2),'}')
        elif f==6:
            S=fields(v); print('service',S[0][1].decode(),'{')
            for f2,x in S:
                if f2==2: d2=dict(fields(x)); print('  rpc',d2[1].decode(),'(',d2[2].decode(),') ->',d2[3].decode())
            print('}')
