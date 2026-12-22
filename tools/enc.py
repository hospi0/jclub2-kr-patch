# -*- coding: utf-8 -*-
"""한글 ↔ SJIS 1수준 한자 자리 배정, 부호 정리, 줄바꿈. 문자표 trans/charmap.txt 는 첫 배포 뒤 고정(뒤에만 추가)"""
import re,os,functools
def slots():
    o=[]
    for a in range(0x88,0x99):
        for b in range(0x40,0xfd):
            if b==0x7f or b in(0x40,0x5c): continue
            c=a<<8|b
            if 0x889f<=c<=0x9872: o.append(c)
    return o
SL=slots(); P='trans/charmap.txt'
def ks():
    r=[]
    for a in range(0xb0,0xc9):
        for b in range(0xa1,0xff): r.append(bytes([a,b]).decode('euc-kr'))
    return r
M=list(open(P,encoding='utf-8').read().strip()) if os.path.exists(P) else ks()
IX={c:i for i,c in enumerate(M)}
def code(c):
    if c not in IX: IX[c]=len(M); M.append(c)
    return SL[IX[c]]
def save(): assert len(M)<=len(SL); open(P,'w',encoding='utf-8').write(''.join(M))
T={'。':'.','、':',','！':'!','？':'?','·':'・','‘':"'",'’':"'",'“':'「','”':'」','—':'―','–':'-','～':'~','：':':','（':'(','）':')','％':'%%'}
def norm(t):
    t=''.join(T.get(c,c) for c in t)
    t=re.sub(r'([.,!?…」:])[ \u3000]+(?=[^\s])',r'\1',t)
    return t
def enc(t):
    o=b''
    for c in t:
        o+=code(c).to_bytes(2,'big') if '가'<=c<='힣' else c.encode('cp932')
    return o
def dec(b):
    R={SL[i].to_bytes(2,'big'):c for c,i in IX.items()}; o='';i=0
    while i<len(b):
        x=b[i:i+2]
        if x in R: o+=R[x]; i+=2
        elif 0x81<=b[i]<=0x9f or b[i]>=0xe0: o+=x.decode('cp932'); i+=2
        else: o+=bytes([b[i]]).decode('cp932'); i+=1
    return o
FW={'s':10,'d':3,'m':12,'p':3,'D':8,'o':10,'g':8,'T':10,'$':10,'j':8,'S':10,'c':2}
MW={'SIAI':16,'sensyu':10,'adana':12,'keka':5,'RA_TOP_S':10,'red':10,'yellow':10}
def W(t):
    t=re.sub(r'%-?0?(\d*)([a-zA-Z$])',lambda m:'x'*(int(m[1]) if m[1] else FW.get(m[2],6)),t.replace('%%','%'))
    t=re.sub(r'#([A-Za-z0-9_]+)#',lambda m:'x'*(3 if len(m[1])<=2 else MW.get(m[1],9)),t); t=re.sub(r'>[A-Z]|<','',t)
    return sum(0 if c<' ' else 1 if c<'\x7f' or '\uff61'<=c<='\uff9f' else 2 for c in t)
END='.!?…」'
def words(t):
    """토막: (글, 앞에 공백 있나, 앞에서 끊어도 되나, 문장 끝 뒤인가)"""
    o=[]
    for w in t.split(' '):
        k=re.split(r'(?<=[.!?…」,])(?=[^.!?…」,)\d])',w)
        for i,x in enumerate(k): o.append((x,i==0 and bool(o),bool(i and k[i-1][-1:] in END)))
    return o
def flow(t,width,maxl):
    """한 문단(줄바꿈 없음) → 줄 목록(균형) 또는 None"""
    A=words(t); n=len(A); w=[W(a[0]) for a in A]
    @functools.lru_cache(None)
    def f(i,left):
        if i==n: return (0,())
        if left==0: return None
        best=None; s=0
        for j in range(i,n):
            s+=w[j]+(1 if j>i and A[j][1] else 0)
            if s>width: break
            r=f(j+1,left-1)
            if r is None: continue
            sl=(width-s)/width; c=sl*sl
            if j+1<n:
                c+=0 if A[j+1][2] else .25 if A[j][0][-1:]==',' else .4
                if len(A[j][0])==1 and not A[j][0][-1:] in END: c+=.05
            else: c=c*.5+(.6 if j==i and n>1 and not (i and A[i][2]) and s<14 else 0)
            c+=.02+r[0]
            if best is None or c<best[0]: best=(c,((i,j),)+r[1])
        return best
    r=f(0,maxl)
    if r is None: return None
    return [''.join((' ' if k>i and A[k][1] else '')+A[k][0] for k in range(i,j+1)) for i,j in r[1]],r[0]
def lay(paras,width,maxl):
    """문단 목록 → 전체 줄 수 ≤ maxl"""
    best=None
    def rec(k,left,acc,cost):
        nonlocal best
        if k==len(paras):
            if best is None or cost<best[1]: best=(acc,cost)
            return
        for m in range(1,left-(len(paras)-k-1)+1):
            r=flow(paras[k],width,m)
            if r and len(r[0])==m: rec(k+1,left-m,acc+r[0],cost+r[1])
    rec(0,maxl,[],0)
    return best and best[0]
