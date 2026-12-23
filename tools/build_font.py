# -*- coding: utf-8 -*-
"""ZENFONT.BIN(16×16 1비트, 게임이 12×12 로 줄여 찍음) = 줄인 뒤 Galmuri11 이 그대로 나오는 그림 · ETC_MDL.BIN(12×12 1비트 이어 붙임) = Galmuri11"""
import sys; sys.path[:0]=['tools']
import numpy as np, enc
from PIL import Image,ImageDraw,ImageFont
G='C:/claude/utils/font/Galmuri-v2.40.3/'
F11=ImageFont.truetype(G+'Galmuri11.ttf',12)
def g16(a):
    """12×12 그림 a 를 게임의 16→12 줄임(4×4 합 ≥8, tools/build_aa.py)에 넣으면 a 가 그대로 나오는 16×16"""
    k=[0,1,1,2]; ix=[q*3+j for q in range(4) for j in k]; return a[np.ix_(ix,ix)]
def shrink(z):
    """게임 줄임 흉내 → 12×12 참/거짓"""
    return np.kron(np.asarray(z,int),np.ones((3,3),int)).reshape(12,4,12,4).sum((1,3))>=8
def g11(c):
    im=Image.new('L',(12,12)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((0,11),c,fill=255,font=F11,anchor='ls'); return np.array(im)>127
def zoff(L,T):
    if L<=0x87: n=(L-0x81)*192+T-0x40
    elif L==0x88: n=768+T-0x90
    else: n=880+(L-0x89)*192+T-0x40
    return n*32
def lin(L,T): return (L-0x81)*188+T-(0x40 if T<0x7f else 0x41)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    z=bytearray(open('work/disc/ZENFONT.BIN','rb').read()); e=bytearray(open('work/disc/ETC_MDL.BIN','rb').read()); B=0x3ba94; seen=set()
    zo=bytes(z)
    for c in enc.M:
        L,T=enc.enc(c); o=zoff(L,T); assert o not in seen and o+32<=len(z) and T not in(0x7f,); seen.add(o)
        t=g11(c); a=g16(t); assert t.any() and (shrink(a)==t).all(),c; z[o:o+32]=np.packbits(a,axis=1).tobytes()
        q=B+(lin(L,T)-lin(0x88,0x9f))*18; assert B<=q<=0x48b0e-18; e[q:q+18]=np.packbits(g11(c).ravel()).tobytes()
    for c in '０１２３４５６７８９ＡＢＣＤＥＦＧＨＩＪＫＬＭＮＯＰＱＲＳＴＵＶＷＸＹＺａｂｃｄｅｆｇｈｉｊｋｌｍｎｏｐｑｒｓｔｕｖｗｘｙｚ！？％（）':     # 전각 영숫자도 같은 글꼴, 칸 가운데
        a=g11(chr(ord(c)-0xfee0)); w=np.flatnonzero(a.any(0)); t=np.zeros((12,12),bool); n=w[-1]-w[0]+1; x=(12-n)//2; t[:,x:x+n]=a[:,w[0]:w[-1]+1]
        o=zoff(*c.encode('cp932')); a=g16(t); assert o not in seen and (shrink(a)==t).all(); z[o:o+32]=np.packbits(a,axis=1).tobytes()
    open('work/new_t/ZENFONT.BIN','wb').write(z); open('work/new_t/ETC_MDL.BIN','wb').write(e); print('글자',len(seen))
    def show(t):
        r=[]
        for c in t:
            b=enc.enc(c) if c in enc.M else c.encode('cp932')
            o=zoff(*b); r.append(np.unpackbits(np.frombuffer(bytes(z[o:o+32]),np.uint8)).reshape(16,16))
        x=np.concatenate(r,1); r=[]
        for c in t:
            b=enc.enc(c) if c in enc.M else c.encode('cp932'); q=B+(lin(*b)-lin(0x88,0x9f))*18
            r.append(np.pad(np.unpackbits(np.frombuffer(bytes(e[q:q+18]),np.uint8)).reshape(12,12),((2,2),(0,4))))
        return np.concatenate([x,np.concatenate(r,1)])
    im=np.concatenate([show('힘가각뢰쥐뷔닭흙슈팅골킥퍼홈런츠바'),show('클럽을운영하시겠습니까감독님안녕하')]); Image.fromarray((im*255).astype(np.uint8)).resize((im.shape[1]*4,im.shape[0]*4),0).save('work/pv/font.png')
