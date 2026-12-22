# -*- coding: utf-8 -*-
"""종합력 도표·순위 번호·미정 판·이름 글쇠판"""
from gfxlib import *
from gfxspec1 import I
from gfxspec4 import src
from gfxspec6 import fillin,dil
from build_name import KEY
def run():
    GRP[0]='나머지'
    for f,a in(('PRGM_D1.BIN',0x44b20),('PRACTICE.SPR@0',0x3f960)):
        P=get(f,a,160,130); O=P.copy(); m=(P>0)&((P<8)|(P==15)); T=(((20,0,142,14),'팀 종합력',12),((60,17,108,28),'공격',9),((118,46,160,57),'수비',9),((0,46,42,57),'전술',9),((26,119,66,130),'시스템',9),((98,119,132,130),'체력',9))
        for (x0,y0,x1,y1),t,H in T:
            z=np.zeros(P.shape,bool); z[y0:y1,x0:x1]=True; Q=np.where(z&m,P,0); b=bbox(Q!=0); LOG.append((t,b)) if f[3]=='G' else None
            mm=(O>0) if H==12 else m; P[z&mm]=0; N=np.zeros(P.shape,int); N[b[1]:b[3],b[0]:b[2]]=1; al={'수비':'r','전술':'l'}.get(t,'c')
            if H==12: N=np.where(z&mm,O,0); kdraw.paint(N,b,t,slant=0,spread=.05)
            else: b=(b[0],b[1],b[2],min(b[1]+10,130)); kdraw.paint(N,(b[0],b[1],b[2],b[1]+9),t,bg=0,H=9,fill=[1,1,1,2,2,3,3,4,4],dark=6,edge='none',only=range(1,7),slant=.15,align=al,spread=.1)
            P=np.where(N!=0,N,P)
        put(f,a,P)
    cells('PRGM_D0.BIN',0x65c0,32,16,[f'{i}위' for i in range(1,20)],slant=.15,spread=.05)
    P=get('SCH.DAT',0x16f38,80,24); M=np.zeros(P.shape,bool); M[3:22,21:59]=True; t=(P==15)|(P<=1); M&=dil(dil((P>=13)&dil(P<=1,2),1),1)|dil(P==15,2); B=fillin(np.repeat(P[...,None],3,2),M,R=2,sx=16,sy=12,ban=(P>=15)&~M)[...,0].astype(int)
    a=kdraw.fit('미정',32,14,.15,850,.15); A=np.zeros(P.shape); A[5:19,24:24+a.shape[1]]=a; k=A>.45; e=kdraw.shift(k,1,1)&~k; P=B; P[e]=1; P[(A>.25)&~k&~e]=0xc; P[k]=15; put('SCH.DAT',0x16f38,P)
    # 이름 입력 글쇠판 5행×10열
    n,a,w,h,b=src(488); P=get(n,a,w,h,b); O=P.copy(); L=[]
    global KB; KB=O
    cw,ch=w/10,h/5
    F=[]
    for i,t in enumerate(KEY):
        c,r=i//5,i%5; x0,x1=round(c*21.1),round(c*21.1)+22; y0,y1=round(r*ch),round(r*ch+ch); L.append((x0,y0,x1,y1,t))
    LOG.append(('글쇠',w,h,KEY[:12]))
    for x0,y0,x1,y1,t in L: P[y0:y1,x0:x1]=0
    for x0,y0,x1,y1,t in L:
        q=O[y0:y1,x0:x1]; bb=bbox(q!=0)
        if not t.strip(): continue
        N=np.zeros(P.shape,int); hh=13
        kdraw.paint(N,(x0,y0+2,x1,y0+2+hh),t,bg=0,H=hh,fill=np.linspace(1,6,hh),dark=15,edge='se',only=range(1,16),slant=0,spread=.05); P=np.where(N!=0,N,P)
    put(n,a,P,b)
