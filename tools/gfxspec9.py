# -*- coding: utf-8 -*-
"""타이틀 로고 «プロサッカークラブをつくろう!» → «프로 사커 클럽을 만들자!»
TITLE.BIN@5ce44 안 64×49 RGB555 텍스처 4장(가로로 이어 256×49). 바탕을 되살린 뒤 흰 글자·얇은 테두리·검은 그림자. ™ 는 원본 점 그대로"""
import sys; sys.path[:0]=['tools']
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import gfxlib
N='TITLE.BIN@5ce44'; O=(0x103c0,0x12e40,0x146c0,0x15f40); W,H=256,49; SS=8
FT=ImageFont.truetype('tools/font/BlackHanSans-Regular.ttf',400)
# 글자, 왼쪽, 오른쪽, 위, 아래 (점)
LAY=[('프',6,28,3,40),('로',28,50,3,40),('사',54,76,3,40),('커',76,97,3,40),('클',102,125,3,40),('럽',125,147,3,40),('을',147,170,3,40),('만',175,197,3,40),('들',197,220,3,40),('자',220,240,3,40),('!',240,247,3,40)]
def load():
    d=gfxlib.data(N); return np.concatenate([np.frombuffer(d[o:o+W//4*H*2],'>u2').reshape(H,W//4) for o in O],1).astype(int)
def rgb(S): return np.stack([S&31,S>>5&31,S>>10&31],2).astype(float)
def dil(m,n):
    for _ in range(n): q=m.copy(); q[1:]|=m[:-1]; q[:-1]|=m[1:]; q[:,1:]|=m[:,:-1]; q[:,:-1]|=m[:,1:]; m=q
    return m
def back(C):
    """초록 바탕: 글자에서 떨어진 점은 원본, 나머지는 색 흐름(2차)+원본 잡티"""
    r,g,b=C[...,0],C[...,1],C[...,2]; X,Y=np.meshgrid(np.arange(W)/W,np.arange(H)/H)
    green=(g>14)&(g-r>4)&(g-b>2); inside=np.zeros((H,W),bool); inside[:,4:251]=True
    near=dil(~green&inside,2); ok=green&inside&~near
    A=np.stack([np.ones_like(X),X,Y,X*X,X*Y,Y*Y,X**3],2); c,*_=np.linalg.lstsq(A[ok],C[ok],rcond=None); fit=A@c; e=C[ok]-fit[ok]
    R=np.random.RandomState(7); n=e[R.randint(len(e),size=(H,W))]
    out=C.copy(); m=inside&~ok; out[m]=(fit+n*.8)[m]; print('바탕으로 쓴 점',int(ok.sum()),'새로 채운 점',int(m.sum()),'오차',e.std(0).round(2)); return out,ok
def mask():
    M=[]
    for c,x0,x1,y0,y1 in LAY:
        b=FT.getbbox(c); g=Image.new('L',(b[2]-b[0],b[3]-b[1])); ImageDraw.Draw(g).text((-b[0],-b[1]),c,font=FT,fill=255); g=g.crop(g.getbbox())
        g=g.resize(((x1-x0)*SS-SS,(y1-y0)*SS),Image.LANCZOS); z=Image.new('L',(W*SS,H*SS)); z.paste(g,(x0*SS+SS//2,y0*SS)); M.append(z)
    def sl(z):   # 살짝 기울임
        k=.10; return z.transform(z.size,Image.AFFINE,(1,k,-k*22*SS,0,1,0),Image.BICUBIC)
    return [sl(z) for z in M]
def down(z): return np.asarray(z.resize((W,H),Image.BOX),float)/255
def draw(S):
    C=rgb(S); out,_=back(C); M=mask(); body=M[0]
    for z in M[1:]: body=ImageChops.lighter(body,z)
    body=body.filter(ImageFilter.MinFilter(5))      # 획 사이 틈을 0.5점 넓힘
    edge=body.filter(ImageFilter.MaxFilter(11)); sh=Image.new('L',body.size)     # 테두리 0.6점, 그림자는 아래로 5점 끌어내림
    for k in range(0,5*SS+1,4): sh=ImageChops.lighter(sh,ImageChops.offset(edge,k//4,k))
    for a,col in((down(sh),(1,2,2)),(down(edge),(6,7,6)),(down(body),(30.5,30.5,30.5))): out=out*(1-a[...,None])+np.array(col)*a[...,None]
    q=np.clip(np.rint(out),0,31).astype(int); R=q[...,0]|q[...,1]<<5|q[...,2]<<10|0x8000
    R[:,:4]=S[:,:4]; R[:,251:]=S[:,251:]
    tm=np.zeros((H,W),bool); tm[43:,235:250]=True; R[tm]=S[tm]     # ™
    return R
def run():
    S=load(); R=draw(S); gfxlib.GRP[0]='타이틀 로고'
    for i,o in enumerate(O):
        a=S[:,i*64:i*64+64].astype('>u2').tobytes(); b=R[:,i*64:i*64+64].astype('>u2').tobytes()
        assert gfxlib.data(N)[o:o+len(a)]==a and len(a)==len(b); gfxlib.REC.append((N,o,64,H,16,a,b,'타이틀 로고'))
    return S,R
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); S,R=run()
    im=lambda s:Image.fromarray((rgb(s)*255/31).astype(np.uint8)).resize((W*6,H*6),0)
    P=Image.new('RGB',(W*6,H*12+10)); P.paste(im(S),(0,0)); P.paste(im(R),(0,H*6+10)); P.save('미리보기/타이틀_로고_전후.png')
