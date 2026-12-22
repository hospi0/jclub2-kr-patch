# -*- coding: utf-8 -*-
"""이름 입력 글자판: 글쇠 50개 = 자음 10묶음 × 모음 5묶음, 누르면 그 묶음 글자 목록(원래 «か→かがカ下化…» 자리)."""
import sys,struct; sys.path[:0]=['tools']
import enc
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
COL=['ㄱㄲㅋ','ㄴ','ㄷㄸㅌ','ㄹ','ㅁ','ㅂㅃㅍ','ㅅㅆ','ㅇ','ㅈㅉㅊ','ㅎ']
ROW=[(0,1,2,3),(4,5,6,7),(8,9,10,11,12),(13,14,15,16,17),(18,19,20)]
KEY=[chr(0xac00+(CHO.index(c[0])*21+r[0])*28) for c in COL for r in ROW]
def lists():
    ks=[c for c in (bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff))]
    o=[]
    for c in COL:
        for r in ROW:
            L=[x for x in ks if CHO[(ord(x)-0xac00)//588] in c and (ord(x)-0xac00)%588//28 in r]
            L.sort(key=lambda x:(c.index(CHO[(ord(x)-0xac00)//588]),ord(x))); o.append(L)
    assert sum(map(len,o))==2350; return o
def patch(d):
    d=bytearray(d); B=0x6028000; A=0x746c; T=0x8e8c; org=open('work/disc/NAME.BIN','rb').read()
    assert d[A:T+52*8]==org[A:T+52*8]
    p=A
    for i,L in enumerate(lists()):
        s=b''.join(enc.enc(x) for x in L); assert len(s)==len(L)*2
        struct.pack_into('>IHH',d,T+i*8,B+p,len(L),0); d[p:p+len(s)]=s; p+=len(s)
    end=struct.unpack_from('>I',org,T+50*8)[0]-B; end=min(end,struct.unpack_from('>I',org,T+51*8)[0]-B); assert p<=end,(p,end)
    d[p:end]=bytes(end-p); print('글자판',''.join(KEY),max(map(len,lists())),hex(p),hex(end)); return bytes(d)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); f='work/new_t/NAME.BIN'; open(f,'wb').write(patch(open(f,'rb').read()))
