# -*- coding: utf-8 -*-
"""한글 그림 글자: 원본 조각의 줄별 색·그림자·테두리를 색 번호 공간에서 따라 그린다."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import functools
SS=8
@functools.lru_cache(None)
def font(px,wg=800):
    f=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',px); f.set_variation_by_axes([wg]); return f
@functools.lru_cache(None)
def body(px,wg):
    b=font(px,wg).getbbox('가한글를핸'); return b[1],b[3]
def cover(text,H,slant=0.0,wg=800,maxw=None,minw=None,gap=0.0,minscale=0.5):
    """글자 덮임 0~1 (행 H, 폭 가변). 폭이 maxw 를 넘으면 가로로 줄이고, 짧으면 gap(칸 비율)만큼 벌림"""
    px=H*SS; 
    for _ in range(3): t,b=body(px,wg); px=max(8,round(px*H*SS/(b-t)))
    t,b=body(px,wg); f=font(px,wg); hh=b-t; x=0; P=[]
    for i,c in enumerate(text):
        a=f.getlength(c); P.append((x,c)); x+=a*(0.72 if c==' ' else 1)+(gap*H*SS if i<len(text)-1 else 0)
    pad=int(slant*hh)+SS*2; im=Image.new('L',(int(x)+pad*2+px,hh+SS*4),0); d=ImageDraw.Draw(im)
    for X,c in P: d.text((pad+X,-t+SS*2),c,font=f,fill=255)
    if slant: im=im.transform(im.size,Image.AFFINE,(1,slant,-slant*(SS*2+hh),0,1,0),Image.BICUBIC)
    bb=im.getbbox(); 
    if not bb: return np.zeros((H,1))
    im=im.crop((bb[0],SS*2,bb[2],SS*2+hh)); w=im.size[0]/SS
    W=max(1,int(np.ceil(w)))
    if maxw and w>maxw: W=maxw; im=im.resize((W*SS,hh),Image.LANCZOS)
    else: z=Image.new('L',(W*SS,hh)); z.paste(im,(0,0)); im=z
    im=im.resize((W*SS,H*SS),Image.LANCZOS); a=np.asarray(im,float)/255
    return a.reshape(H,SS,W,SS).mean((1,3))
def fit(text,W,H,slant,wg,spread):
    a=cover(text,H,slant,wg,maxw=W)
    n=len(text)
    if spread and n>1 and a.shape[1]<W:      # 원본처럼 자간을 조금 벌림
        g=min(spread,(W-a.shape[1])/((n-1)*H))
        if g>0.02: a=cover(text,H,slant,wg,maxw=W,gap=g*0.97)
    return a
def rowfill(p,m,dark,inv=False):
    """줄마다 글자 속 색 번호: 밝은 쪽(번호 작은 쪽) 25% 자리, 세 줄 매끈"""
    h=p.shape[0]; r=[]
    for y in range(h):
        v=p[y][m[y]]; v=v[v!=dark]
        r.append(np.nan if len(v)<2 else float(np.percentile(v,25 if not inv else 75)))
    r=np.array(r); ok=~np.isnan(r)
    if not ok.any(): return np.full(h,1.)
    r=np.interp(np.arange(h),np.nonzero(ok)[0],r[ok])
    if not inv and h>4:                     # 이웃보다 튀는 어두운 줄은 직선 추세+2 로 제한
        c=np.polyfit(np.arange(h),r,1); lo=np.percentile(r,20); r=np.minimum(r,np.maximum(np.polyval(c,np.arange(h))+1.5,lo))
        r=np.minimum(r,max(8,lo+4) if 14<=dark<=15 else r)
    q=np.pad(r,1,'edge'); return np.array([np.median(q[i:i+3]) for i in range(h)])
def shift(m,dy,dx):
    o=np.zeros_like(m); h,w=m.shape; o[max(0,dy):h+min(0,dy),max(0,dx):w+min(0,dx)]=m[max(0,-dy):h-max(0,dy),max(0,-dx):w-max(0,dx)]; return o
SE=((0,1),(1,0),(1,1)); ALL=tuple((a,b) for a in(-1,0,1) for b in(-1,0,1) if a or b)
def paint(P,box,text,bg=0,slant=0.18,align='c',edge=None,dark=None,fill=None,wg=800,spread=0.35,H=None,bgimg=None,area=None,lum=None,only=None,dy=0,gamma=1.0,deep=0):
    """P(번호 배열)의 box(x0,y0,x1,y1) 글자를 지우고 text 를 그림. bg=바탕 번호 / bgimg=바탕 배열. area=새 글자가 써도 되는 폭 범위"""
    x0,y0,x1,y1=box; O=P[y0:y1,x0:x1].copy(); base=(np.full(O.shape,bg) if bgimg is None else bgimg[y0:y1,x0:x1]).astype(int)
    m=O!=base
    used=np.unique(O[m]) if m.any() else np.array([1,15])
    if dark is None: dark=int(used.max())
    out=(max(ALL if False else [1]))
    if edge is None:                        # 글자 왼쪽·위쪽 둘레가 어두우면 테두리꼴
        core=m&(O<=np.percentile(O[m],35)); l=shift(core,0,-1)&~core; s=(O[l]>=dark-2)&m[l] if l.any() else np.array([0]); edge='all' if s.mean()>.6 else 'se'
    K=ALL if edge=='all' else SE if edge=='se' else ()
    if deep: K=tuple((i,j) for i in range(0,deep+1) for j in range(0,deep+1) if (i or j) and abs(i-j)<=1)
    ax0,ax1=area or (x0,x1); AW=ax1-ax0
    pr=deep or (1 if K else 0); pl=1 if edge=='all' else 0
    ys=np.nonzero(m.any(1))[0]; ty0,ty1=(ys[0],ys[-1]+1) if len(ys) else (0,y1-y0)
    HH=ty1-ty0-(pr if K else 0)-(1 if edge=='all' else 0)
    if H: d=HH-H; ty0+=d//2; HH=H
    f=fill if fill is not None else rowfill(O[ty0:ty1],m[ty0:ty1],dark)
    f=np.asarray(f,float) if np.ndim(f) else np.full(HH,float(f))
    f=np.interp(np.linspace(0,1,HH),np.linspace(0,1,len(f)),f)
    a=fit(text,AW-pr-pl,HH,slant,wg,spread); w=a.shape[1]
    X={'l':ax0+pl,'c':ax0+pl+(AW-pr-pl-w)//2,'r':ax1-pr-w}[align]; Y=y0+ty0+(1 if edge=='all' else 0)+dy
    P[y0:y1,x0:x1]=base
    full=(np.full(P.shape,bg) if bgimg is None else bgimg).astype(int); A=np.zeros(P.shape); Hh=P.shape[0]
    for i in range(HH):
        if 0<=Y+i<Hh: A[Y+i,X:X+w]=a[i]
    M=A>0.45; S=np.zeros_like(M)
    for dy_,dx_ in K: S|=shift(M,dy_,dx_)
    Q=P.astype(int); Q[S]=dark; F=np.zeros(P.shape); 
    for i in range(HH):
        if 0<=Y+i<Hh: F[Y+i]=f[i]
    U=np.array(sorted(set(used.tolist())|{dark}|({int(round(v)) for v in f} if isinstance(fill,(int,list)) else set()))) if only is None else np.array(only)
    L=(lambda v:np.asarray(v,float)) if lum is None else (lambda v:np.interp(np.asarray(v,float),np.arange(len(lum)),lum))
    t=A>0.16; al=np.clip((A-0.05)/0.72,0,1)**gamma
    under=np.where(S|(full==bg)&(bg==0),dark,full) if K else full if bg or bgimg is not None else np.full(P.shape,dark)
    lv=L(under)+(L(F)-L(under))*al
    idx=U[np.abs(L(U)[None,None,:]-lv[...,None]).argmin(2)]
    # 투명 바탕 바깥 가장자리는 덮임 0.3 이상만
    t&=(S|(A>0.3)|(full!=0)); Q[t]=idx[t]; P[:]=Q
    return (X,Y,X+w,Y+HH)
