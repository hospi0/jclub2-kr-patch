# -*- coding: utf-8 -*-
"""코드가 한 바이트씩 직접 찍는 글자(금액 형식 %d·%$ 의 億·万·兆 등): mov #앞,Rn / mov.b Rn,@Rm / add #1,Rm / mov #뒤,Rn' / mov.b → 한글 번호로.  work/new_t 에 적용"""
import sys,os,glob; sys.path[:0]=['tools']; import enc
MAP={'億':'억','万':'만','兆':'조','円':'엔'}
def scan(d):
    """(앞 바이트 자리, 뒤 바이트 자리, 글자)"""
    o=[]
    for i in range(0,len(d)-12,2):
        if d[i]>>4!=0xe or not(0x81<=d[i+1]<=0x9f or 0xe0<=d[i+1]<=0xea): continue
        n=d[i]&15
        s=next((j for j in range(i+2,i+8,2) if d[j]>>4==2 and d[j+1]==(n<<4)),None)          # mov.b Rn,@Rm
        if s is None: continue
        m=d[s]&15
        for j in range(s+2,s+12,2):
            if d[j]>>4==0xe:
                q=d[j]&15; t=next((k for k in range(j+2,j+8,2) if d[k]==0x20|m and d[k+1]==(q<<4)),None)
                if t is not None:
                    try: c=bytes([d[i+1],d[j+1]]).decode('cp932')
                    except UnicodeDecodeError: break
                    o.append((i+1,j+1,c))
                break
    for i in range(0,len(d)-12,2):                    # r0 로: mov #앞,r0 / mov.b r0,@(n,Rm) / mov #뒤,r0 / mov.b r0,@(n+1,Rm)
        if d[i]==0xe0 and 0x81<=d[i+1]<=0x9f and d[i+2]==0x80 and d[i+4]==0xe0 and d[i+6]==0x80 and d[i+7]==d[i+3]+1:
            try: o.append((i+1,i+5,bytes([d[i+1],d[i+5]]).decode('cp932')))
            except UnicodeDecodeError: pass
    return o
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); import collections; C=collections.Counter(); K=collections.Counter(); n=0
    for p in sorted(glob.glob('work/disc/*')):
        if os.path.getsize(p)>9e6: continue
        o=open(p,'rb').read(); S=scan(o)
        if not S: continue
        f=os.path.basename(p); q='work/new_t/'+f; d=bytearray(open(q if os.path.exists(q) else p,'rb').read()); C.update(c for *_,c in S)
        for a,b,c in S:
            if c in MAP: v=enc.enc(MAP[c]); assert (d[a],d[b]) in((o[a],o[b]),tuple(v)),(f,hex(a)); d[a],d[b]=v; K[f]+=1
            elif '--list' in sys.argv: print(f,hex(a),repr(c))
        if '--list' not in sys.argv and K[f]: open(q,'wb').write(d); n+=1
    print('코드가 찍는 글자',dict(C)); print('고친 파일',n if n else len(K),'곳',sum(K.values()),collections.Counter(K.values()))
