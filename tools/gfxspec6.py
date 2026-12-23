# -*- coding: utf-8 -*-
"""배경 그림(VDP2) 속 글자: 위 띠·순위표 머리·사진 설명·달 이름·우승 그림·도시 정보판"""
import functools,sys
from concurrent.futures import ProcessPoolExecutor
from gfxlib import *
from gfxspec4 import src
from gfxspec5 import onpanel
from PIL import Image,ImageDraw,ImageFont
def pal(b): p=np.frombuffer(b,'>u2').astype(int); return np.stack([(p&31),(p>>5&31),(p>>10&31)],1)*8.0
def rawrec(n,a,new,w,h,bpp=8):
    o=data(n)[a:a+len(new)]
    if o!=new: REC.append((n,a,w,h,bpp,o,new,GRP[0]))
def quant(rgb,P,idx): idx=np.array(sorted(idx)); return idx[((rgb[...,None,:]-P[idx])**2).sum(-1).argmin(-1)]
def dil(m,r=1):
    o=m.copy()
    for y in range(-r,r+1):
        for x in range(-r,r+1): o|=kdraw.shift(m,y,x)
    return o
def fillin(I,M,R=3,sx=40,sy=26,ban=None):
    """가림막 M 자리를 둘레 무늬에서 옮겨 메움(본보기 채우기)"""
    I=I.astype(float).copy(); M=M.copy(); H,W=M.shape; I[M]=0
    while M.any():
        n=sum(kdraw.shift(~M,a,b).astype(int) for a in(-1,0,1) for b in(-1,0,1)); E=np.argwhere(M&(n>0)); E=sorted(E.tolist(),key=lambda q:-n[q[0],q[1]]); K=~M if ban is None else ~M&~ban; done=[]
        for y,x in E:
            y0,y1,x0,x1=max(R,y-sy),min(H-R,y+sy),max(R,x-sx),min(W-R,x+sx); best=None
            py=np.clip(np.arange(y-R,y+R+1),0,H-1); px=np.clip(np.arange(x-R,x+R+1),0,W-1); t=I[np.ix_(py,px)]; k=K[np.ix_(py,px)].astype(float)
            yy,xx=np.mgrid[y0:y1:2,x0:x1:2]; yy,xx=yy.ravel()+(y&1)*0,xx.ravel(); g=K[yy,xx]; yy,xx=yy[g],xx[g]
            o=np.arange(-R,R+1); YY=yy[:,None,None]+o[None,:,None]; XX=xx[:,None,None]+o[None,None,:]; s=I[YY,XX]; ok=K[YY,XX]
            d=(((s-t)**2).sum(-1)*k*ok).sum((1,2))/np.maximum(1,(k*ok).sum((1,2))); d=np.where((k*ok).sum((1,2))<k.sum()*.7,1e9,d)+((yy-y)**2+(xx-x)**2)*.05
            i=int(d.argmin()); done.append((y,x,I[yy[i],xx[i]].copy()))
        for y,x,v in done: I[y,x]=v; M[y,x]=False
    return I
@functools.lru_cache(None)
def serif(px): f=ImageFont.truetype('C:/Windows/Fonts/NotoSerifKR-VF.ttf',px); f.set_variation_by_axes([900]); return f
def scover(t,H,slant,maxw):
    SS=8; px=int(H*SS*1.12); f=serif(px); b=f.getbbox('가한글를핸'); hh=b[3]-b[1]; x=0;P=[]
    for c in t: P.append((x,c)); x+=f.getlength(c)*(.7 if c in' ·' else .97)
    pad=int(slant*hh)+16; im=Image.new('L',(int(x)+2*pad,hh+32)); d=ImageDraw.Draw(im)
    for X,c in P: d.text((pad+X-(f.getlength(c)*.15 if c=='·' else 0),16-b[1]),c,font=f,fill=255)
    im=im.transform(im.size,Image.AFFINE,(1,slant,-slant*(16+hh),0,1,0),Image.BICUBIC); q=im.getbbox(); im=im.crop((q[0],16,q[2],16+hh)); W=min(maxw,int(np.ceil(im.size[0]/SS))); im=im.resize((W*SS,H*SS),Image.LANCZOS)
    return (np.asarray(im,float)/255).reshape(H,SS,W,SS).mean((1,3))
CAP='아마미오시마·오시마 명주|후쿠시마현·소마 노마오이 축제|이바라키현·미토 코몬 동상|이즈 제도·신생 미하라산|아키타현·나마하게|토쿠시마현·아와오도리|치바현·땅콩 수확|미에현·부부 바위|카가와현·코토히라궁|효고현·비너스 브리지 야경|사가현·카라츠 쿤치|나가노현·젠코지|야마가타현·자오|쿠마모토현·쿠마모토성|아이치현·나고야성|오사카부·오사카성|오이타현·벳푸|미야자키현·니치난 해안|오키나와현·슈리성|카고시마현·사쿠라지마|야마구치현·아키요시도|코치현·사카모토 료마 동상|나가사키현·평화기념상|아오모리현·네부타 축제|미야기현·옛 데와 가도, 오쿠노호소미치|후쿠오카현·다자이후 텐만구|쿄토부·키요미즈데라|와카야마현·세이간토지와 나치 폭포|이시카와현·켄로쿠엔|니가타현·사도 타키기노|토야마현·타테야마|기후현·시라카와고|후쿠이현·토진보|시즈오카현·차밭과 후지산|나라현·와카쿠사산 산불놀이|에히메현·에히메 귤과 우와해|시가현·비와호와 치쿠부섬|히로시마현·이츠쿠시마 신사|오카야마현·세토 대교|홋카이도·삿포로 시계탑|톳토리현·톳토리 사구|이와테현·차그차그 우마코|토치기현·닛코 토쇼구|군마현·오제가하라|사이타마현·나가토로 뱃놀이|토쿄도·토쿄 타워|카나가와현·요코하마 차이나타운|야마나시현·오시노에서 본 후지산|시마네현·이즈모 대사'.split('|')
def photo(i):
    F=data('PHOTO_FG.BIN')[i*0x7000:]; P=pal(F[6:518]); f=np.frombuffer(F[518:518+26624],np.uint8).reshape(128,208).astype(int)
    core=np.zeros(f.shape,bool); L=P[f].mean(-1); core[105:128]=(L>=244)[105:128]
    # 글자 = 검은 둘레가 붙은 흰 점
    dk=dil(L<70,1); c=core&dk; 
    for _ in range(3): c|=dil(c,1)&core
    if i in(12,31,18,25,37,48,28): c&=True
    M=dil(c,2); M[122:]|=dil(c,3)[122:]&(L<40)[122:]; M[:104]=False; b=bbox(c); y0=88
    J=P[f][y0:]; m=M[y0:]; J=fillin(J,m); full=P[f].copy(); full[y0:]=J
    H=14; a=scover(CAP[i],H,.2,200); w=a.shape[1]; X=min(b[2]+1,206)-w; X=max(2,X); Y=108
    A=np.zeros(f.shape); A[Y:Y+H,X:X+w]=a; A=np.clip(A*1.25,0,1); S=dil(A>.3,1).astype(float); S2=np.maximum(S,kdraw.shift(A>.3,2,1)); R=full*(1-S2[...,None]*.92); R=R*(1-A[...,None])+248*A[...,None]
    ch=M|(S2>0); ch[:y0]=False; N=f.copy(); N[ch]=quant(R[ch],P,set(np.unique(f).tolist())); return N.astype(np.uint8).tobytes()
def photos():
    GRP[0]='사진'
    with ProcessPoolExecutor(10) as ex: R=list(ex.map(photo,range(49)))
    for i,b in enumerate(R): rawrec('PHOTO_FG.BIN',i*0x7000+518,b,208,128); rawrec('PHOTO.BIN',i*0x8000+6032,b,208,128)
def months():
    GRP[0]='달'
    T=None
    for i in range(1,13):
        n=f'MN_{i:02d}.DG2'; d=data(n); w,h=int.from_bytes(d[2:4],'big'),int.from_bytes(d[4:6],'big'); P=pal(d[6:518]); f=np.frombuffer(d[518:518+w*h],np.uint8).reshape(h,w).astype(int); m=f!=0
        if i==1: T=m[28:54,82:102]
        best=max(((m[y:y+26,x:x+20]==T).mean(),y,x) for y in range(20,40) for x in range(40,w-19)); _,y,x=best; LOG.append((n,best))
        x0,x1=x,min(w,x+20); sub=P[f[y+1:y+20,x0:x1]]; ms=m[y+1:y+20,x0:x1]; col=np.array([np.percentile(sub[:,c][ms[:,c]].mean(-1),80) if ms[:,c].any() else np.nan for c in range(x1-x0)]); ok=~np.isnan(col); ok&=np.arange(len(col))>0; c=np.polyfit(np.arange(len(col))[ok],col[ok],1)
        f[y:y+26,x0:x1]=np.where(True,0,0)
        a=kdraw.cover('월',19,0,850,maxw=18); aw=a.shape[1]; A=np.zeros(f.shape); X=x0+1+(18-aw)//2; A[y+1:y+20,X:X+aw]=np.clip(a[:min(19,h-y-1),:min(aw,w-X)]*1.2,0,1)
        S=np.zeros(f.shape,bool)
        for k in range(1,5): S|=kdraw.shift(A>.5,k,0)|(kdraw.shift(A>.5,k,1) if k>2 else False)
        g=np.clip(np.polyval(c,np.arange(w)-x0),70,246); R=np.where(S[...,None],np.array([20.,20,20]),0); C=np.stack([g*1.0,g*.99,g*.93],1)[None].repeat(h,0); R=R*(1-A[...,None])+C*A[...,None]
        t=S|(A>.45); used=set(np.unique(np.frombuffer(d[518:518+w*h],np.uint8)).tolist())-{0}; f[t]=quant(R[t],P,used); rawrec(n,518,f.astype(np.uint8).tobytes(),w,h)
def win():
    GRP[0]='우승'
    def rgb(n): p=np.frombuffer(data(n)[6:6+352*224*2],'>u2').reshape(224,352).astype(int); return np.stack([p&31,p>>5&31,p>>10&31],2).astype(float)
    a,b=rgb('EVBG44.DG2'),rgb('OPEN_BG.DG2'); y0,y1,x0,x1=60,134,136,334
    r=(a+.7)/(b+.7); q=np.zeros((224,352,3)); W=np.zeros((224,352)); W[:134]=1; W[y0:y1,x0:x1]=0; r=np.clip(r,.2,1.5)*W[...,None]
    def blur(z,k):
        for ax in(0,1):
            c=np.cumsum(np.pad(z,[(k+1,k) if i==ax else (0,0) for i in range(z.ndim)]),ax); z=np.take(c,range(2*k+1,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-2*k-1),ax)
        return z
    rr=blur(r,14); ww=blur(W,14); rf=np.where(ww[...,None]>20,rr/np.maximum(ww[...,None],1),np.nan)
    for ch in range(3):                        # 빈 가운데는 좌우 직선 잇기
        for y in range(y0,y1):
            v=rf[y,:,ch]; ok=~np.isnan(v); rf[y,:,ch]=np.interp(np.arange(352),np.nonzero(ok)[0],v[ok])
    B=a.copy(); B[y0:y1,x0:x1]=(b*rf)[y0:y1,x0:x1]; D_=np.clip(np.minimum(np.minimum(np.arange(x0,x1)-x0,x1-1-np.arange(x0,x1))[None],(np.arange(y0,y1)-y0)[:,None]*3)/9,0,1)[...,None]; B[y0:y1,x0:x1]=B[y0:y1,x0:x1]*D_+a[y0:y1,x0:x1]*(1-D_)
    # 금색 입체 글자
    Z=4; F=ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf',75*Z); F.set_variation_by_axes([900]); O=np.zeros((224*Z,352*Z,3)); T=np.zeros((224*Z,352*Z))
    for c,qd in(('우',((150,70),(226,66),(226,132),(146,132))),('승',((246,66),(322,72),(326,132),(243,132)))):
        g=Image.new('L',(100*Z,110*Z)); d=ImageDraw.Draw(g); d.text((10*Z,0),c,font=F,fill=255); g=g.crop(g.getbbox()); gw,gh=g.size; vx,vy=236,140
        def put_(s):
            Q=[((vx+(x-vx)*s)*Z,(vy+(y-vy)*(.985+.015*s if False else s))*Z) for x,y in qd]
            src_=[(0,0),(gw,0),(gw,gh),(0,gh)]; M=[];V=[]
            for (u,v),(x,y) in zip(src_,Q): M+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]; V+=[u,v]
            return np.asarray(g.transform((352*Z,224*Z),Image.PERSPECTIVE,np.linalg.solve(np.array(M,float),np.array(V,float)).tolist(),Image.BICUBIC),float)/255
        yy,xx=np.mgrid[0:224*Z,0:352*Z]/Z
        for k in range(26,-1,-1):
            s=1-.0075*k; A=put_(s)
            if k: t=k/26; base=np.array([17.,11,3])*(1-t)+np.array([6.,3.5,1])*t; base=base*(0.75+.35*np.clip((yy-66)/66,0,1))[...,None]
            else:
                u=np.clip(((xx-(150 if c=='우' else 246))/76*.55+(yy-66)/66*.45),0,1) if c=='우' else np.clip(.35+((xx-246)/76*.45+(yy-66)/66*.2),0,1); K=np.array([[30,30,19],[31,29,14],[29,24,12],[25,19,9]],float); base=np.stack([np.interp(u,[0,.35,.7,1],K[:,j]) for j in range(3)],-1)
                E=np.asarray(Image.fromarray((A*255).astype(np.uint8)).transform((352*Z,224*Z),Image.AFFINE,(1,0,-3,0,1,-3)),float)/255; base=base+((1-E)*3)[...,None]
            O=O*(1-A[...,None])+base*A[...,None]; T=T*(1-A)+A
    O=O.reshape(224,Z,352,Z,3).mean((1,3)); T=T.reshape(224,Z,352,Z).mean((1,3)); T[134:]=0
    R=B*(1-T[...,None])+O; R=np.where((T>0)[...,None],R,B); R[134:]=a[134:]; R=np.clip(np.round(R),0,31).astype(int); v=(0x8000|R[...,0]|R[...,1]<<5|R[...,2]<<10).astype('>u2'); org=np.frombuffer(data('EVBG44.DG2')[6:6+352*224*2],'>u2').reshape(224,352); v[134:]=org[134:]
    v=v.copy(); o=(np.ones((224,352),bool)); o[y0:y1,x0:x1]=False; v[o]=org[o]; rawrec('EVBG44.DG2',6,v.astype('>u2').tobytes(),352,224,16)
def chart():
    GRP[0]='순위표 머리'
    Wd={'CHART':((66,115,'클럽명'),(127,153,'승점'),(166,180,'승'),(190,204,'패'),(223,249,'득점'),(264,290,'실점'),(302,341,'득실차')),
        'CHART2':((66,115,'클럽명'),(127,153,'승점'),(163,177,'승'),(187,201,'패'),(211,226,'무'),(235,261,'득점'),(270,296,'실점'),(304,341,'득실차')),
        'GCHART':((27,53,'순위'),(74,100,'득점'),(251,301,'클럽명'))}
    for n in('CHART','CHART2','CHART3','CHART4','GCHART'):
        B=data(n+'.BIN'); M=np.frombuffer(B[0x1e000:0x1e800],'>u2').reshape(32,32); D=np.frombuffer(B[:0x1e000],np.uint8).reshape(-1,2,2,8,8).transpose(0,1,3,2,4).reshape(-1,16,16); 
        P=pal(B[0x1e800:0x1ea00]); ty=1; I=np.concatenate([np.concatenate([D[(M[y,x]&0x3ff)//2] for x in range(22)],1) for y in range(1,3)]).astype(int); O=I.copy()
        W=Wd[{'CHART3':'CHART2','CHART4':'CHART'}.get(n,n)]; J=P[I]; t0,t1=(9,24) if n!='GCHART' else (9,26)
        L=J.mean(-1)
        for a,b,t in W:
            bg=J.copy(); u=np.unique(I[t0:t1,a-4:b+4])
            for y in range(t0,t1):
                l=I[y,a-3]; r=I[y,min(351,b+2)]; bg[y,a-2:b+2]=np.linspace(P[l],P[r],b-a+4)
            tm=(L>120)&(np.abs(J-bg).sum(-1)>30); ys=np.nonzero(tm[t0:t1,a:b].sum(1)>=2)[0]; y0,y1=t0+ys[0],t0+ys[-1]+1; H=y1-y0
            fr=np.array([np.percentile(L[y,a:b][tm[y,a:b]],75) if tm[y,a:b].any() else np.nan for y in range(y0,y1)]); ok=~np.isnan(fr); fr=np.interp(np.arange(H),np.nonzero(ok)[0],fr[ok])
            c=kdraw.fit(t,b-a,H,0,800,.1); w=c.shape[1]; X=(a+b-w)//2; A=np.zeros(L.shape); A[y0:y1,X:X+w]=np.clip(c*1.2,0,1); S=np.zeros(L.shape,bool)
            for q in kdraw.SE: S|=kdraw.shift(A>.45,*q)
            R=np.where(S[...,None],0,bg); F=np.zeros(L.shape); F[y0:y1]=fr[:,None]; R=R*(1-A[...,None])+F[...,None]*A[...,None]
            z=np.zeros(L.shape,bool); z[t0:t1,a-2:b+2]=True; keep=z&~S&(A<.2)
            idx=set(u.tolist())|set(np.unique(I[t0:t1]).tolist()); 
            zero=[k for k in idx if k==0]; q=quant(R,P,[k for k in idx if k!=0] or [0]); 
            for y in range(t0,t1):
                l=I[y,a-3]; r=I[y,min(351,b+2)]
                if l==r: q[y][keep[y]]=l
            O[z]=q[z]
        nb=bytearray(B[:0x1e000]); seen={}
        for y in range(2):
            for x in range(22):
                k=int(M[y+1,x]&0x3ff)//2; s=O[y*16:y*16+16,x*16:x*16+16]
                if (s!=I[y*16:y*16+16,x*16:x*16+16]).any(): nb[k*256:k*256+256]=s.reshape(2,8,2,8).transpose(0,2,1,3).astype(np.uint8).tobytes(); LOG.append((n,'겹침',k)) if k in seen and seen[k]!=nb[k*256:k*256+256] else None; seen[k]=bytes(nb[k*256:k*256+256])
        lo,hi=min(seen),max(seen)+1; rawrec(n+'.BIN',lo*256,bytes(nb[lo*256:hi*256]),16,(hi-lo)*16); PV.append((n,P[I],P[O]))
PV=[]
def band():
    GRP[0]='위 띠'
    from v2m import load
    V,cr=load(36); P=pal(cr.byteswap()[:256].astype('>u2').tobytes()); A0=0x26f78; D=np.frombuffer(data('B_MONTH.BIN')[A0:A0+64*176],np.uint8).reshape(-1,8,8).astype(int)
    def grab(t,b): return np.concatenate([np.concatenate([N[i] for i in r],1) for r in(t,b)])
    N=D.copy(); CF=ImageFont.truetype('tools/font/Galmuri11-Condensed.ttf',12)
    def back(I,t,b):
        for r,o in((t,0),(b,8)):
            for j,i in enumerate(r): N[i]=I[o:o+8,j*8:j*8+8]
    Y=[0x98,0x9b,0x9c]
    def one(t,b,x0,x1,s,white=False,y0=2,y1=15,px=False):
        I=grab(t,b); O=I.copy(); R0=P[I]; rng=np.random.RandomState(7); H=y1-y0
        for y in range(16):
            row=I[y,x0:x1]
            if white: O[y,x0:x1]=row[np.isin(row,(0x90,0x91,0x92,0x93,0x94))][0] if np.isin(row,(0x90,0x91,0x92,0x93,0x94)).any() else {3:0x90}.get(y,0x90)
            else: g=row[(row>=0x81)&(row<=0x8f)]; g=g if len(g) else I[max(0,y-1)][(I[max(0,y-1)]>=0x81)&(I[max(0,y-1)]<=0x8f)]; g=g if len(g) else np.array([0x86]); O[y,x0:x1]=g[rng.randint(0,len(g),x1-x0)]
        if not s: back(O,t,b); return               # 글자 끝 조각만 지움
        if not white or px:
            im=Image.new('1',(20,24)); ImageDraw.Draw(im).text((3,3),s,font=CF,fill=1); q=np.asarray(im); bb=bbox(q); q=q[bb[1]:bb[3],bb[0]:bb[2]]; h_,w_=q.shape; yy=15-h_-(1 if h_<12 else 0); xx=x0+max(0,(8-w_)//2); Q=np.zeros(I.shape,bool); Q[yy:yy+h_,xx:xx+w_]=q
            sh=kdraw.shift(Q,0,1)&~Q; sh[:,:x0]=False; sh[:,x1:]=False; O[sh]=0x7e if white else 0x9c; O[Q]=0x9e if white else 0x98; LOG.append((s,w_,h_)); back(O,t,b); return
        c=kdraw.fit(s,x1-x0,H,0,700,0); w=c.shape[1]; X=x0+(x1-x0-w)//2; A=np.zeros(I.shape); A[y0:y1,X:X+w]=np.clip(c*1.25,0,1); B=P[O]; F=P[0x9e if white else 0x98]
        R=B*(1-A[...,None])+F*A[...,None]; t_=A>.12; al=[0x9d,0x9e,0x7d,0x7c,0x7e,0x7f,0x95,0x96,0x97,0x90,0x91,0x92] if white else [0x98,0x99,0x9a,0x9b,0x9c]+list(range(0x83,0x90)); O[t_]=quant(R[t_],P,al); back(O,t,b)
    one([29,30],[47,48],0,8,'년',y0=1); one([29,30],[47,48],8,16,'차',y0=1); D[:]=N
    one([33],[51],0,8,'월',y0=1); one([35],[53],0,8,'주',y0=1)
    one([113,114],[116,117],0,8,'전',y0=1); one([113,114],[116,117],8,16,'반',y0=1); D[:]=N
    one([119,120],[121,122],0,8,'후',y0=1); one([119,120],[121,122],8,16,'반',y0=1); D[:]=N
    one([113,114,115],[116,117,118],16,19,''); D[:]=N      # 半 의 오른쪽 끝(셋째 칸)
    one([165,166],[167,168],0,16,'억',True,y0=3,y1=15); one([39,40,41,42],[57,58,59,60],9,18,'만',True,y0=3,y1=15,px=True); one([39,40,41,42],[57,58,59,60],18,27,'엔',True,y0=3,y1=15,px=True)
    D0=np.frombuffer(data('B_MONTH.BIN')[A0:A0+64*176],np.uint8).reshape(-1,8,8)
    for i in range(176):
        if (N[i]!=D0[i]).any(): assert i not in(39,57),i; rawrec('B_MONTH.BIN',A0+i*64,N[i].astype(np.uint8).tobytes(),8,8)
    PV.append(('띠',*[np.concatenate([np.concatenate([P[X[i]] for i in r],1) for r in([29,30,95,33,95,35,119,120,115,113,114,115,39,165,166,39,40,41,42],[47,48,96,51,96,53,121,122,118,116,117,118,57,167,168,57,58,59,60])]) for X in(D0,N)]))
def town():
    GRP[0]='도시 정보'
    for k in(777,813):
        n,a,w,h,b=src(k); P=get(n,a,w,h,b); O=P.copy()
        M=np.zeros(P.shape,bool)
        for x0,y0,x1,y1 in((109,10,158,64),(186,11,206,24),(111,68,205,82)): M[y0:y1,x0:x1]=P[y0:y1,x0:x1]<0x3d
        # 구슬(•)과 콜론은 그대로
        M[:66,157:186]=False; B=fillin(np.repeat(P[...,None],3,2),M,R=3,sx=30,sy=20,ban=(P<0x3d)&~M)[...,0].astype(int); 
        for x0,y0,x1,y1,t in((109,11,156,24,'인구'),(109,24,156,38,'땅값'),(109,37,156,51,'교통'),(109,50,156,64,'축구 인기'),(188,11,206,24,'만 명'),(111,68,205,82,'연간 강우량/기온')):
            e0=186 if t=='만 명' else x0; P[y0:y1,e0:x1]=B[y0:y1,e0:x1]; H=10; W=x1-x0-2
            if t in('인구','땅값','교통'):
                c=np.zeros((H,42))
                for ch,xx in((t[0],2),(t[1],30)): g=kdraw.cover(ch,H,0,700,maxw=12); c[:,xx:xx+g.shape[1]]=np.maximum(c[:,xx:xx+g.shape[1]],g[:,:42-xx])
            else: c=kdraw.fit(t.replace(' ','') if t=='만 명' else t,W,H,0,700,.1)
            X=x0+1+(0 if t in('인구','땅값','교통','축구 인기') else (W-c.shape[1])//2); Y=y0+2; A=np.zeros(P.shape); A[Y:Y+H,X:X+c.shape[1]]=c; m=A>.42; P[dil(m,1)]=0x3a; P[(A>.25)]=0x2a; P[m]=0x22; P[A>.62]=0x14
        put(n,a,P,b)
def misc():
    GRP[0]='기록실 머리'
    for k,W in((323,((24,54,'순위'),(74,102,'득점'),(250,302,'클럽명'))),(335,((44,71,'순위'),(250,302,'클럽명')))):
        n,a,w,h,b=src(k); P=get(n,a,w,h,b)
        for x0,x1,t in W: onpanel(P,(x0,2,x1,15),t,side=2,slant=0,edge='se',dark=0xe,H=11,only=range(1,15),fill=[2,3,3,4,4,5,5,6,7,8,8],spread=.05)
        put(n,a,P,b)
    for k,t,x1 in((642,'해외 C',66),(645,'해외 B',66),(646,'해외 A',66),(644,'국내',58)):
        n,a,w,h,b=src(k); P=get(n,a,w,h,b); q=11 if k==644 else 9; o=P.copy(); x0=10
        for y in range(h):
            if P[y,6]==0 or y<q and k!=644 and False: P[y,x0:x1]=0; continue
            r0=np.median(P[y,5:9]); r1={644:np.median(P[y,60:64])}.get(k,float(np.median(P[y,51:54]))); P[y,x0:x1]=np.interp(np.arange(x0,x1),[8,53],[r0,r1])
        base=P.copy(); ys=np.nonzero((o[:,x0:50]!=base[:,x0:50]).sum(1)>3)[0]; H=14; c=kdraw.fit(t,x1-x0-6,H,.2,800,.25 if k==644 else .05); y0=(4 if k==644 else 3); A=np.zeros(P.shape); X=x0+4; A[y0:y0+H,X:X+c.shape[1]]=c
        S=np.zeros(P.shape,bool)
        for q_ in kdraw.SE: S|=kdraw.shift(A>.45,*q_)
        R=np.where(S,0xf4,P).astype(float); g=np.linspace(1,0x30,H); F=np.zeros(P.shape); F[y0:y0+H]=g[:,None]; al=np.clip(A*1.25,0,1); t_=(A>.2)&(S|(A>.4)|(P!=0)); R0=np.where((P==0)&~S,0xc0,R); P=np.where(t_,np.maximum(1,np.round(R0*(1-al)+F*al)),R).astype(int)
        put(n,a,P,b)
def run():
    for f in(band,chart,months,win,town,misc)+(() if 'nophoto' in sys.argv else (photos,)): f()
if __name__=='__main__':
    import gfxprev; sys.path[:0]=['work']
    run()
    for l in LOG: print(l)
    W=[(t,Image.fromarray(np.concatenate([np.clip(a,0,255),np.full((2,a.shape[1],3),255.),np.clip(b,0,255)]).astype(np.uint8))) for t,a,b in PV]; S=Image.new('RGB',(1420,1500)); y=0
    for t,i in W: S.paste(i.resize((i.size[0]*4,i.size[1]*4),0),(0,y)); y+=i.size[1]*4+6
    S.save('work/pv/s0.png')
    S=Image.new('RGB',(1500,1300)); x=y=0
    for r in REC:
        if r[7]=='달': b=data(r[0]); im=Image.fromarray(np.clip(pal(b[6:518]),0,255).astype(np.uint8)[np.frombuffer(r[6],np.uint8).reshape(r[3],r[2])]).resize((r[2]*2,r[3]*2),0); (x,y)=(0,y+180) if x+im.size[0]>1500 else (x,y); S.paste(im,(x,y)); x+=im.size[0]+4
        if r[7]=='우승':
            for j,q in enumerate((r[5],r[6])): p=np.frombuffer(q,'>u2').reshape(224,352).astype(int); S.paste(Image.fromarray((np.stack([p&31,p>>5&31,p>>10&31],2)*8).astype(np.uint8)).resize((704,448)),(j*710,750))
    S.save('work/pv/s1.png')
    S=Image.new('RGB',(5*418,10*150)); k=0
    for r in REC:
        if r[0]=='PHOTO_FG.BIN': d=data(r[0]); im=Image.fromarray(np.clip(pal(d[r[1]-512:r[1]]),0,255).astype(np.uint8)[np.frombuffer(r[6],np.uint8).reshape(128,208)[56:]]).resize((416,144)); S.paste(im,(k%5*418,k//5*150)); k+=1
    S.save('work/pv/s2.png')
    print(gfxprev.sheet([r for r in REC if r[7] in('도시 정보','기록실 머리')],'work/pv/s3',3))
