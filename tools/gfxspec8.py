# -*- coding: utf-8 -*-
"""6판: 바탕이 꽉 차서(색 0 이 적어) 첫 조사에서 빠졌던 메뉴 창·판·명패·제목. 화면 색표(work/cram_practice.bin)로 색을 맞춤"""
import pickle
from gfxlib import *
from gfxspec1 import I,U
GRAY=np.repeat(np.arange(256)[:,None],3,1).astype(float); PV=[]
def cram(i,n): v=np.frombuffer(open('work/cram_practice.bin','rb').read(),'>u2')[i:i+n].astype(int); return np.stack([v&31,v>>5&31,v>>10&31],1)*8.
def quant(rgb,PAL,idx): idx=np.array(sorted(idx)); return idx[((rgb[...,None,:]-PAL[idx])**2).sum(-1).argmin(-1)]
def rowcol(R,B,m,q=.6):
    """줄마다 글자 속 색(바탕에서 가장 먼 쪽)"""
    h=R.shape[0]; d=np.sqrt(((R-B)**2).sum(-1)); top=np.percentile(d[m],85); c=np.full((h,3),np.nan)
    for y in range(h):
        z=m[y]&(d[y]>=q*top)
        if z.sum()>=2: c[y]=np.median(R[y][z],0)
    ok=~np.isnan(c[:,0])
    for k in range(3): c[:,k]=np.interp(np.arange(h),np.nonzero(ok)[0],c[ok,k])
    p=np.pad(c,((1,1),(0,0)),'edge'); return np.array([np.median(p[i:i+3],0) for i in range(h)])
def draw(P,PAL,box,text,BG,H=None,slant=.18,align='c',area=None,halo=None,used=None,spread=.1,col=None,dy=0,wg=800,gain=1.25):
    """box 안을 BG(번호 배열)로 되돌리고 text 를 화면 색 기준으로 그림. halo=(색, [(dy,dx)…])"""
    x0,y0,x1,y1=box; used=used or set(np.unique(P).tolist()); O=P.copy(); R=PAL[O]; B=PAL[BG]
    m=np.zeros(P.shape,bool); m[y0:y1,x0:x1]=np.abs(R-B).sum(-1)[y0:y1,x0:x1]>30
    b=bbox(m) or box; b=(b[0],b[1],b[2],b[3])
    c=col if col is not None else rowcol(R[b[1]:b[3]],B[b[1]:b[3]],m[b[1]:b[3]]); c=np.asarray(c,float).reshape(-1,3)
    P[y0:y1,x0:x1]=BG[y0:y1,x0:x1]
    if not text: return b
    a0,a1=area or (b[0],b[2]); pad=1 if halo else 0; HH=H or b[3]-b[1]-2*pad
    k=kdraw.fit(text,a1-a0-2*pad,HH,slant,wg,spread); w=k.shape[1]; X={'l':a0+pad,'c':(a0+a1-w)//2,'r':a1-pad-w}[align]; Y=(b[1]+b[3]-HH)//2+dy
    A=np.zeros(P.shape); A[Y:Y+HH,X:X+w]=np.clip(k*gain,0,1); C=np.zeros(P.shape+(3,)); C[Y:Y+HH]=np.stack([np.interp(np.linspace(0,1,HH),np.linspace(0,1,len(c)),c[:,j]) for j in range(3)],1)[:,None] if len(c)>1 else c
    D=PAL[P]; ch=np.zeros(P.shape,bool)
    if halo:
        S=np.zeros(P.shape)
        for u,v in halo[1]: S=np.maximum(S,kdraw.shift(A,u,v))
        S=np.clip(S*1.15,0,1); D=D*(1-S[...,None])+np.asarray(halo[0],float)*S[...,None]; ch|=S>.12
    D=D*(1-A[...,None])+C*A[...,None]; ch|=A>.12; P[ch]=quant(D[ch],PAL,used); return b
ALL8=[(a,b) for a in(-1,0,1) for b in(-1,0,1)]
def streak(P,box,side='r',src=None):
    """가로 결 판: 글자 자리 줄마다 바로 옆 무늬를 뒤집어 이어 붙임"""
    x0,y0,x1,y1=box; B=P.copy(); w=x1-x0
    for y in range(y0,y1):
        r=P[y,x1:x1+w] if side=='r' else P[y,x0-w:x0][::-1]
        while len(r)<w: r=np.concatenate([r,r[::-1]])
        r=r[:w]; B[y,x0:x1]=r[::-1] if side=='r' else r
    return B
def ramp(P,box,PAL,used,wm=999):
    """좌우로 밝기가 변하는 가로 결: 양 끝 평균을 직선으로 잇고 옆 무늬의 결만 얹음"""
    x0,y0,x1,y1=box; R=PAL[P].copy(); B=P.copy(); w=x1-x0; W=P.shape[1]; t=np.linspace(0,1,w)[:,None]
    for y in range(y0,y1):
        l=R[y,max(0,x0-5):x0-1].mean(0) if x0>2 else None; e=min(W,x1+min(w,wm)); g=R[y,x1:e]; r=R[y,x1:x1+5].mean(0); l=r if l is None else l
        tex=g-np.array([np.convolve(np.pad(g[:,j],4,'edge'),np.ones(9)/9,'valid') for j in range(3)]).T
        while len(tex)<w: tex=np.concatenate([tex,tex[::-1]])
        B[y,x0:x1]=quant(l*(1-t)+r*t+tex[:w][::-1],PAL,used)
    return B
def show(n,O,P,PAL): PV.append((n,PAL[O],PAL[P]))
def menus():
    GRP[0]='연습 메뉴 창'; n='PRACTICE.SPR@0'
    for a,w,h,c,T in((0x7e40,80,72,0x3a0,'선수 배치|시스템|DF 타입|전술 변경'),(0x9b60,64,56,0x3a0,'라인|리베로|스위퍼'),(0xa260,64,96,0x3a0,'공수 균형|공격 중시|수비 중시|존 프레스|카운터'),(0xae60,80,48,0x3c0,'한 달 지시|매번 지시'),
                     (0xb5e0,80,112,0x3d0,'개인 육성|연계 강화|시스템|전술|지시 해제'),(0xc760,80,128,0x3d0,'개인 육성|기초 연습|특별 연습|시스템|전술|감독에게 맡김|지시 해제'),(0xdb60,80,72,0x3b0,'연습 실행|코치 코멘트|지시 해제|뒤로')):
        P=get(n,a,w,h); O=P.copy(); PAL=cram(c,16); T=T.split('|'); hh=int(np.nonzero((P[:,3]==14)|(P[:,3]==15)|(P[:,3]==12))[0][-1])
        q=P!=15; ys=np.nonzero((P[:,6:w-8]==15).mean(1)>.05)[0]; t0,t1=int(ys[0]),int(ys[-1])+1; g=(t1-t0)/len(T)
        BG=O.copy(); BG[t0:t1,4:w-4]=15; used=set(np.unique(O).tolist())-{0}
        for i,t in enumerate(T): y0,y1=round(t0+i*g),round(t0+(i+1)*g); draw(P,PAL,(4,y0,w-4,y1),t,BG,H=13,slant=.18,align='c',area=(6,w-7),used=used,spread=.12)
        put(n,a,P); LOG.append((n,hex(a),t0,t1,round(g,2))); show(T[0],O,P,PAL)
    a=0x42250+0x480; b0=None
    for i,t in enumerate(('지시 해제','뒤로')):
        P=get(n,a+i*0x240,72,16); b=bbox(P!=0); b0=b0 or b; O=P.copy(); kdraw.paint(P,b,t,align='l',H=13,area=(b0[0],b0[2]),**I); put(n,a+i*0x240,P); show(t,O,P,GRAY*17)
    # 왼쪽 회색 판
    P=get(n,0x3d9d0,88,104); O=P.copy(); PAL=cram(0x680,16); BG=O.copy(); BG[17:27,3:42]=O[7:17,3:42]; BG[17:27,46:85]=O[7:17,46:85]
    for x0,x1,t in((3,42,'지지난번'),(46,85,'지난번')): draw(P,PAL,(x0,17,x1,27),t,BG,H=9,slant=0,align='c',area=(x0,x1),col=PAL[1],spread=.05,wg=700)
    put(n,0x3d9d0,P); show('회색 판',O[:40],P[:40],PAL)
def guide():
    GRP[0]='연계력'; n='GUIDELCG.SPR'; P=get(n,0,304,98,8); O=P.copy(); PAL=cram(0x400,256); box=(97,3,200,30); used=set(np.unique(P[0:31,85:225]).tolist()); BG=ramp(P,box,PAL,used,24)
    sh=[(2,2),(2,3),(3,2),(3,3),(3,4),(4,3),(1,2),(2,1)]
    draw(P,PAL,box,'연계력',BG,H=18,slant=.2,area=(105,194),halo=((0,0,0),sh),used=used,spread=.55,col=PAL[1],dy=-1); put(n,0,P,8); show('연계력',O,P,PAL)
def panels():
    GRP[0]='판'
    # 경기 안내판(어두운 글자)
    n='PRGM_D0.BIN'; P=get(n,0x3000,192,62,8); O=P.copy(); rng=np.random.RandomState(3); BG=P.copy(); reg=P[11:55,81:135]; used=set(np.unique(P[11:55,81:135]).tolist())
    base=lambda y,x:61+(y-11)*.28+(x-81)*.17
    for y in range(12,55):
        for x in range(81,135): BG[y,x]=int(np.clip(round(base(y,x)+rng.choice([-3,0,0,0,0,3])),58,79))
    BG=np.where(np.isin(BG,list(used)),BG,GRAY[:1,0].astype(int)+68)
    for y0,y1,t in((11,26,'경기장'),(26,40,'관중 수'),(40,55,'킥오프')): draw(P,GRAY,(81,y0,135,y1),t,BG,H=11,slant=0,align='c',area=(83,133),col=[4,4,4],used=used,spread=.12,halo=None)
    put(n,0x3000,P,8); show('경기판',O,P,GRAY)
    # 금융 투자 판: 짙은 글자에 흰 테두리
    n='ZMTOUSI.SPR@0'
    for a,w,h,L in((0,256,68,((9,0,66,16,'투자 금액'),(9,32,66,48,'누계 금액'))),(0x5a00+8*232,232,72,((7,0,64,16,'투자 금액'),(105,0,162,16,'연간 이자'),(7,32,64,48,'계약 연수'),(105,32,138,48,'만기')))):
        P=get(n,a,w,h,8); O=P.copy(); used=set(np.unique(P).tolist())
        for x0,y0,x1,y1,t in L:
            sub=O[y0:y1,x0:x1]; BG=ramp(O,(x0,y0,x1,y1),GRAY,used,26)
            draw(P,GRAY,(x0,y0,x1,y1),t,BG,H=11,slant=.18,align='l',area=(x0+3,x1),col=[15,15,15],halo=((252,252,252),ALL8),used=used,spread=.1)
        put(n,a,P,8); show('투자',O,P,GRAY)
    # 스폰서 계약 판: 흰 글자
    n='SP_EVENT.DAT'; P=get(n,0x7000,184,56,8); O=P.copy(); used=set(np.unique(P[13:]).tolist())
    for y0,y1,X,t in((12,25,76,'계약 기간'),(28,40,53,'매출'),(43,55,76,'직원 수')):
        BG=ramp(O,(27,y0,X,y1),GRAY,used); BG[:,26]=O[:,26]; draw(P,GRAY,(27,y0,X,y1),t,BG,H=11,slant=0,align='l',area=(27,X),col=[252]*3,used=used,spread=.08)
    put(n,0x7000,P,8); show('계약',O,P,GRAY)
    # 포지션 창(흰 바탕·짙은 글자)
    n='PL_EDIT.DAT'
    for a0,w,y0,y1,x in((0x1c800,80,55,113,17),(0x20000,88,32,91,58)):
        a=a0+x//2; P=get(n,a,w,120); O=P.copy(); BG=O.copy(); f=(O.ravel()==15).astype(int); q=np.diff(np.concatenate([[0],f,[0]])); st=np.nonzero(q==1)[0]; en=np.nonzero(q==-1)[0]; big=[(int(u),int(v)) for u,v in zip(st,en) if v-u>=12 and (y0-2)*w<=u and v<=(y1+1)*w]
        s0,s1=big[0][0],big[-1][1]; BG.ravel()[s0:s1]=15; g=(y1-y0)/4; used=set(np.unique(P[y0:y1]).tolist())
        LOG.append(('창',hex(a),divmod(s0,w),divmod(s1,w)))
        for i,t in enumerate(('골키퍼','디펜더','미드필더','포워드')): q0,q1=round(y0+i*g),round(y0+(i+1)*g); draw(P,GRAY*17,(0,q0,w,q1),t,BG,H=12,slant=.18,align='l',area=(4,w-4),used=used,spread=.12)
        put(n,a,P); show('포지션',O[y0-3:y1+3],P[y0-3:y1+3],GRAY*17)
    for n,a in(('DROOM02.BIN@8760',0),('SP_EVENT.DAT',0x31aa4)):
        P=get(n,a,80,17); O=P.copy(); BG=P.copy(); BG[6:17,7:62]=1; used=set(np.unique(P[6:17,7:62]).tolist()); draw(P,GRAY*17,(7,6,62,17),'시민 단체',BG,H=11,slant=0,align='c',area=(8,61),col=[255]*3,used=used,spread=.1); put(n,a,P); show('시민',O,P,GRAY*17)
def titles():
    GRP[0]='앙케트 제목'; n='RANKMOJI.SPR'; B=' BEST5!!'
    for (a,w),t in zip(((0,136),(0x440,176),(0x9c0,200),(0x1000,200),(0x1640,200),(0x1c80,208),(0x2300,208),(0x2980,160),(0x2e80,200),(0x34c0,224),(0x3bc0,208),(0x4240,232)),
        ('좋아하는 선수','발 빠를 듯한 선수','골을 넣을 듯한 선수','수비 든든할 듯한 선수','체력이 좋을 듯한 선수','통솔력이 있을 듯한 선수','정신력이 강할 듯한 선수','거칠 듯한 선수','초콜릿 주고 싶은 선수','꽃구경 같이 가고 싶은 선수','바다에 같이 갈 선수','이브를 같이 보내고 싶은 선수')):
        P=get(n,a,w,16); O=P.copy(); b=bbox(P!=0)
        if a==0: TP=P[:,68:132].copy()                       # «BEST5!!» 는 원본 점 그대로
        x=max(range(60,w-63),key=lambda x:(P[:,x:x+64]==TP).mean()); LOG.append((t,x,float((P[:,x:x+64]==TP).mean()))); L=P[:,:x-1].copy(); L[:,-1]=0; kdraw.paint(L,bbox(L!=0),t,edge='all',align='l',dark=15,**I); P[:,:x-1]=L; put(n,a,P); show(t,O,P,GRAY*17)
def money():
    GRP[0]='투자'; n='ZMTOUSI.SPR@0'; a=0x4a2c; K=dict(edge='all',dark=15,slant=.12,spread=.05)
    for o,w,t in((0x500,24,'만 엔'),(0x5c0,24,'억'),(0x680,16,'조'),(0x700,16,'년'),(0x780,24,'년째'),(0x8c0,88,'승률'),(0xb80,88,'득실차'),(0xe40,16,'월'),(0xec0,24,'억 엔')):
        P=get(n,a+o,w,16); O=P.copy(); b=bbox(P!=0); kdraw.paint(P,b,t,align='r' if w==88 else 'c',**K); put(n,a+o,P); show(t,O,P,GRAY*17)
    GRP[0]='이름'; a=0x3b7a4; o=data('DROOM03.BIN@9220')[a:a+540]; b=next(r[6] for r in REC if r[2]==72 and r[3]==16 and r[5][:540]==o)    # 마지막 칸은 15줄뿐이라 사본 찾기에서 빠짐
    P=np.frombuffer(b[:540],np.uint8); P=np.stack([P>>4,P&15],1).reshape(15,72).astype(int); O=get('DROOM03.BIN@9220',a,72,15); put('DROOM03.BIN@9220',a,P); show('발렌티아',O,P,GRAY*17)
def plates():
    GRP[0]='명패'
    if 'C' not in GEO:
        for k,a in zip('ABC',(0x66c0,0x78c0,0x8ac0)): plate('DROOM03.BIN@5570',a,72,64,'',save=k)
    for n,b,L in(('CLHOUSE1.BIN',0xb864,((3,'랭킹'),(11,'선수 정보'))),('SCUTMENU.BIN@46a4',0,((5,'국내 선수'),(13,'외국 선수'),(21,'패스워드 선수'),(29,'희망 선수'))),
                 ('SUPPORT.BIN',0x431c,((3,'팬 투표'),(11,'감독에게 의견'),(19,'클럽에 의견'))),('ZMTOUSI.BIN',0x2bc8,((4,'부동산 투자'),(12,'금융 투자')))):
        for i,t in L:
            for j,g in enumerate('ABC'):
                q=b+(i+j)*0x1200; O=get(n,q,72,64,8); plate(n,q,72,64,t,geo=g); r=REC[-1]; assert r[1]==q; show(t,O[40:],np.frombuffer(r[6],np.uint8).reshape(64,72)[40:].astype(int),GRAY)
    R=pickle.load(open('work/pt_MREPORT.BIN.pkl','rb'))
    for i,t in((10,'수지 보고'),(20,'서포터스 클럽'),(31,'시청률'),(42,'대회 기록'),(53,'관중 동원 수')):
        q=R[i][0]; O=get('MREPORT.BIN',q,72,64,8); plate('MREPORT.BIN',q,72,64,t,geo='C'); show(t,O[40:],np.frombuffer(REC[-1][6],np.uint8).reshape(64,72)[40:].astype(int),GRAY)
def run():
    for f in(menus,guide,panels,titles,money,plates): f()
if __name__=='__main__':
    REC[:]=pickle.load(open('work/rec.pkl','rb')); run()
    for l in LOG: print(l)
    from PIL import Image,ImageDraw
    z=4; S=Image.new('RGB',(1900,1900),(70,0,70)); x=y=cw=0; pg=0
    for t,a,b in PV:
        im=Image.fromarray(np.clip(np.concatenate([a,np.full((a.shape[0],2,3),128.),b],1),0,255).astype(np.uint8)); k=z if im.size[0]<250 else 2; im=im.resize((im.size[0]*k,im.size[1]*k),0)
        if y+im.size[1]+4>1900: x+=cw+6; y=cw=0
        if x+im.size[0]>1900: S.save(f'work/pv/s8_{pg}.png'); pg+=1; S=Image.new('RGB',(1900,1900),(70,0,70)); x=y=cw=0
        S.paste(im,(x,y)); y+=im.size[1]+4; cw=max(cw,im.size[0])
    S.save(f'work/pv/s8_{pg}.png'); print(pg+1)
