# -*- coding: utf-8 -*-
"""바뀐 조각 앞뒤 비교 견본: python tools/gfxprev.py 묶음글자 출력 [배율]"""
import numpy as np
from PIL import Image,ImageDraw
def gray(b,w,h,bpp):
    B=np.frombuffer(b,np.uint8)
    if bpp==4: B=np.stack([B>>4,B&15],1).ravel()
    p=B.reshape(h,w).astype(int); v=255-p*15 if bpp==4 else p
    return Image.fromarray(np.stack([np.where(p==0,120,v),np.where(p==0,0,v),np.where(p==0,120,v)],2).astype(np.uint8))
def sheet(R,out,z=2,X=1800,Y=1400):
    I=[]
    def new(): i=Image.new('RGB',(X,Y),(40,40,40)); I.append(i); return i,ImageDraw.Draw(i)
    im,d=new(); x=y=rh=0
    for i,(n,a,w,h,bpp,o,b,gr) in enumerate(R):
        if h>130:                       # 긴 그림은 160줄씩 앞|뒤 나란히
            k=(h+159)//160; s=Image.new('RGB',((w*2+4)*z*k,160*z),(255,255,0)); A,B=gray(o,w,h,bpp),gray(b,w,h,bpp)
            for q in range(k):
                for t,g in enumerate((A,B)): c=g.crop((0,q*160,w,min(h,q*160+160))); s.paste(c.resize((c.size[0]*z,c.size[1]*z),0),((q*(w*2+4)+t*(w+1))*z,0))
        else: s=Image.new('RGB',(w*z,h*z*2+2),(255,255,0))
        if h<=130: s.paste(gray(o,w,h,bpp).resize((w*z,h*z),0),(0,0)); s.paste(gray(b,w,h,bpp).resize((w*z,h*z),0),(0,h*z+2))
        if x+s.size[0]>X: x=0;y+=rh+3;rh=0
        if y+s.size[1]+9>Y: im,d=new();x=y=rh=0
        d.text((x,y),f'{i} {n[:6]}:{a:x}',fill=(255,255,0),font_size=8); im.paste(s,(x,y+9)); x+=max(s.size[0],44)+4; rh=max(rh,s.size[1]+9)
    for i,m in enumerate(I): m.save(f'{out}{i}.png')
    return len(I)
