# -*- coding: utf-8 -*-
import pickle
from gfxlib import *
from gfxspec1 import NK,CK,CU,C40,CJ,I,U
from gfxspec4 import src,G
from PIL import Image,ImageDraw,ImageFont
def pt(f): return pickle.load(open(f'work/pt_{f}.pkl','rb'))
def onpanel(P,box,t,side=3,far=1,**o):
    """단색이 아닌 판 위 글자: 줄마다 양옆 깨끗한 점으로 바탕을 잇고 글자만 다시"""
    x0,y0,x1,y1=box; B=P.copy(); uq=np.unique(P[y0:y1,max(0,x0-6):x1+6])
    for y in range(y0,y1):
        L=np.median(P[y,max(0,x0-side):x0]) if x0>0 else None; R=np.median(P[y,x1:x1+side]) if x1<P.shape[1] else L
        if L is None: L=R
        v=np.linspace(L,R,x1-x0); B[y,x0:x1]=uq[np.abs(uq[None]-v[:,None]).argmin(1)]
    kdraw.paint(P,box,t,bgimg=B,**o)
def run():
    GRP[0]='보고·시설'
    R=pt('ENDGAME.BIN'); f='ENDGAME.BIN'
    for i,t in {0:'수입',1:'지출',13:'만',14:'명',15:'억',17:'만 엔',18:'엔',19:'관객 수입',20:'승리 보너스+순위 상금',21:'시설 부수입',22:'스폰서 수입',23:'기타',24:'승리 프리미엄',25:'경기 운영비',26:'이달의 관전료',27:'관객 수'}.items():
        a,w,h,b=R[i]; P=get(f,a,w,h,b); kdraw.paint(P,bbox(P!=0),t,align='l' if i>18 else 'c',slant=.18 if i>1 else .1,spread=.05); put(f,a,P,b)
    cells(f,0xad28,32,14,'합계',slant=.18,spread=.05)
    f='SINVEST.BIN'; R=pt(f)
    for i,t in {21:'금액',33:'만 엔',34:'억',51:'시설별 설치 수',52:'시설 증설',53:'총 설치 수'}.items():
        a,w,h,b=R[i]; P=get(f,a,w,h,b); kdraw.paint(P,bbox(P!=0),t,slant=.18,spread=.05); put(f,a,P,b)
    f='SISETU02.BIN'; R=pt(f)
    for i,t in {27:'만 엔',28:'억',40:'만 엔',41:'억'}.items():
        a,w,h,b=R[i]; P=get(f,a,w,h,b); kdraw.paint(P,bbox(P!=0),t,slant=.18,spread=.05); put(f,a,P,b)
    a,w,h,b=R[12]; P=get(f,a,w,h,b)
    for x0,x1,t in((10,71,'컨디션'),(105,144,'잔디 교체'),(190,217,'조명')): onpanel(P,(x0,12,x1,27),t,side=2,edge='all',slant=.18,spread=.05,H=12,area=(x0,x1) if t!='잔디 교체' else (92,144),align='r')
    put(f,a,P,b)
    S=dict(slant=.18,spread=.05,hr=(14,17))
    auto('SISETU01.SEG',0x14420,64,18,'시설 증설',**S); auto('SISETU01.SEG',0x14800,32,18,'금액',**S)
    auto('SISETU02.BIN',0x23534,72,17,'연습장 증설',**S); auto('SISETU02.BIN',0x23798,72,17,'오피스로',align='l',**S)
    auto('SISETU03.SEG',0x124ac,72,17,'스타디움으로',align='l',**S); auto('SISETU03.SEG',0x12878,72,17,'오피스로',align='l',**S)
    auto('SISETU03.SEG',0xd050,48,16,'12만 명',**S); auto('SISETU03.SEG',0xd1c0,48,18,'18만 명',**S)
    auto('SP_EVENT.DAT',0x172c8,56,17,'계약 내용',slant=0,spread=.05); auto('SP_EVENT.DAT',0x17530,56,17,'계약 기간',slant=0,spread=.05); auto('SP_EVENT.DAT',0x17760,56,14,'직원 수',slant=0,spread=.05)
    auto('MEETING.BIN',0x26510,96,84,'컨디션|불만|세일즈 포인트|약점|클럽하우스로',hr=(16,18),align='l',**I)
    GRP[0]='경기'
    P=get('CLUBINFO.BIN',0x9f9c,384,16)
    for x0,x1,t in((2,29,'나이'),(31,82,'계약 연수'),(106,134,'연봉'),(162,190,'득점'),(194,221,'카드'),(221,260,'출장 수'),(274,301,'유학'),(337,364,'부상')): kdraw.paint(P,(x0,1,x1,15),t,slant=0,spread=.05)
    put('CLUBINFO.BIN',0x9f9c,P)
    P=get('CMGTURN2.AIF',0xf40,288,92)
    T=dict(bg=3,edge='none',fill=11,dark=11,slant=0,spread=.05,H=11)
    kdraw.paint(P,(12,1,68,12),'득점자',**T); kdraw.paint(P,(222,1,280,12),'부상자',**T); put('CMGTURN2.AIF',0xf40,P)
    for a,t in((0x4300,'득점자'),(0x4900,'부상자')): P=get('CMGTURN2.AIF',a,72,14); kdraw.paint(P,(8,1,68,11),t,**T); put('CMGTURN2.AIF',a,P)
    P=get('GUIDE_CG.SPR',0,352,184,8)
    for y,t in((3,'공격력'),(20,'수비력'),(36,'피로도')): onpanel(P,(253,y,320,y+18),t,slant=.18,spread=.6,edge='none',dark=1,fill=1)
    put('GUIDE_CG.SPR',0,P,8)
    for a,t in((0x2b728,'득점자'),(0x31b28,'기타')):
        P=get('SGAME.BIN',a,320,16,8); onpanel(P,(128,1,190,15),t,slant=.1,spread=.5,edge='none',dark=1); put('SGAME.BIN',a,P,8)
    P=get('SGAME.BIN',0x33d68,112,20,8); onpanel(P,(16,3,97,17),'선수 평가점',slant=0,spread=.05,edge='none',dark=4); put('SGAME.BIN',0x33d68,P,8)
    P=get('MVP.AIF',0,112,25,8); q=bbox(P[:,:47]!=0); kdraw.paint(P,q,'이달의',slant=.18,spread=.05); put('MVP.AIF',0,P,8)
    P=get('MVP.AIF',64*112,112,24,8); kdraw.paint(P,bbox(P!=0),'유학 선수 정보',slant=0,spread=.1); put('MVP.AIF',64*112,P,8)
    W=dict(edge='se',dark=1,slant=0,spread=.05)
    cells('ETC_MDL.BIN',0x2bc00,56,16,'관망|질책|칭찬|작전 변경',**I)
    for a,t in((0x31800,'실황'),(0x318e0,'해설')): cells('ETC_MDL.BIN',a,32,13,t,fill=15,**W)
    for a,w,t in((0x319c0,48,'야츠즈카'),(0x31b00,48,'키무라'),(0x31c40,48,'미즈누마'),(0x31d80,96,'판체타 지롤라모')): cells('ETC_MDL.BIN',a,w,13,t,fill=15,align='l' if w>48 else 'c',**W)
    cells('ETC_MDL.BIN',0x32000,64,14,'피치 리포터',fill=15,align='l',**W)
    P=get('ETC_MDL.BIN',0x33000,208,144)
    for x0,x1,y0,y1,t in((26,106,23,39,'경기로 돌아가기'),(32,98,44,60,'실황 음성'),(32,98,60,76,'실황 텍스트'),(24,106,76,92,'선수명 표시'),(8,120,92,107,'선수명 표시 방식'),(18,112,107,123,'카메라 타입'),(32,98,123,140,'경기 종료')): kdraw.paint(P,(x0,y0,x1,y1),t,H=12,fill=14,**W)
    for x0,x1,t in((130,147,'근'),(155,175,'중'),(183,200,'원')): kdraw.paint(P,(x0,107,x1,123),t,H=12,fill=14,**W)
    put('ETC_MDL.BIN',0x33000,P)
    cells('ETC_MDL.BIN',0x37dc0,80,16,'경기로 돌아가기',fill=15,**W); cells('ETC_MDL.BIN',0x38040,16,16,'근|중|원',fill=15,**W)
    lines('ETC_MDL.BIN',0x38400,144,60,'경기 관전을 그만두고|결과 화면으로 갑니다|-',roll=True,fill=15,**W)
    auto('KEKKA.AIF@0',0x64b0,168,143,'아프리카 챌린지컵|남미 챌린지컵|유럽 챌린지컵|아시아 윈터리그|인터내셔널컵 예선|세계선수권',hr=(23,24),**I)
    GRP[0]='클럽'
    E=dict(H=12,**I); P0=[get('TEAMEDIT.BIN',0x52338+i*0x300,96,16) for i in range(40)]
    o={}; common([(p[:14],bbox(p[:13]!=0)) for p in P0],o)
    for i,p in enumerate(P0): q=p[:13].copy(); kdraw.paint(q,bbox(q!=0),C40[i],**o,**E); p[:13]=q; put('TEAMEDIT.BIN',0x52338+i*0x300,p)
    cells('SCUTMENU.BIN@bc02',0,128,16,'골키퍼|디펜더|미드필더|포워드|주장 후보|지정 없음',align='r',**I); cells('DRAFT_E.BIN@17674',0,88,16,'골키퍼|디펜더|미드필더|포워드|주장 후보|지정 없음',**I)
    # 비서 소개판
    V=((520,'타케나카 미호','B','나가사키','12월 23일','스키＆산악자전거'),(521,'타치바나 에미','O','카나가와','7월 7일','요리＆승마＆영화 감상'),(522,'마틸다=트레이시','A','스페인','4월 24일','스카이다이빙＆사진 촬영'))
    for k,nm,bl,fr,bd,hb in V:
        n,a,w,h,b=src(k); P=get(n,a,w,h,b); q=bbox(P[:19]!=0); o=dict(slant=.18,spread=.05)
        kdraw.paint(P,(20,q[1],148,q[3]),nm,**o); f0=kdraw.rowfill(P[31:42],P[31:42]!=0,15)
        for (y0,y1),lb,v in zip(((44,56),(57,69),(70,82),(83,95)),('혈액형','출신','생일','취미'),(bl,fr,bd,hb)):
            P[y0:y1,4:46]=P[y0:y1,4:46]; o2=dict(H=11,fill=f0,edge='se',dark=15,**o)
            P[y0:y1]=0 if False else P[y0:y1]
            S=P[y0:y1]; S[:]=0; S[0,0]=0; T0=np.zeros_like(S); T0[0:12,5:7]=1
            P[y0:y1]=np.where(T0,1,0); kdraw.paint(P,(5,y0,44,y1),lb,align='l',only=range(1,16),**o2)
            P[y0:y1,46:]=0; P[y0:y1,60]=1; kdraw.paint(P,(46,y0,166,y1),v.replace('＆','&'),only=range(1,16),**o2)
        put(n,a,P,b)
    # 도시 이름: 점 글꼴
    F=ImageFont.truetype('tools/font/Galmuri9.ttf',10)
    for k,t in zip(range(797,813),'후쿠오카현/후쿠오카|이바라키현/카시마시|치바현/이치하라시|치바현/카시와시|사이타마현/우라와시|카나가와현/카와사키시|카나가와현/요코하마시|카나가와현/히라츠카시|시즈오카현/시미즈시|시즈오카현/이와타시|아이치현/나고야시|쿄토부/쿄토시|오사카부/스이타시|오사카부/오사카시|효고현/코베시|히로시마현/히로시마'.split('|')):
        n,a,w,h,b=src(k); im=Image.new('1',(w*2,h),0); d=ImageDraw.Draw(im); d.fontmode='1'; x=0
        L=int(F.getlength(t)); tr=0
        if L>w-1: tr=1
        for i,c in enumerate(t): d.text((x,2),c,font=F,fill=1); x+=int(F.getlength(c))-(1 if c=='/' or i+1<len(t) and t[i+1]=='/' else 0)
        A=np.asarray(im); q=bbox(A); LOG.append((t,L,q)) if q[2]-q[0]>w else None
        A=A[:,q[0]:q[0]+w-1]; P=np.zeros((h,w),int); xx=max(0,min(4,(w-A.shape[1])//2)) if q[2]-q[0]>w-5 else 4; W0=min(w-xx,A.shape[1]); P[:,xx:xx+W0]=np.where(A[:,:W0],3,0); put(n,a,P,b)
    # 정렬 단추
    for k,t in((843,'가나다순'),(844,'지역별')):
        n,a,w,h,b=src(k); P=get(n,a,w,h,b); B=P.copy(); x0,x1=(7,47) if k==843 else (4,34)
        for y in range(2,12): v=np.bincount(P[y,x0:x1],minlength=16); B[y,x0:x1]={2:3,3:5,4:6,5:7,6:9,7:0xa,8:0xa,9:0xb,10:0xc,11:0xd}[y]
        kdraw.paint(P,(x0,2,x1,12),t,bgimg=B,edge='none',fill=15,dark=15,slant=0,spread=.05); put(n,a,P,b)
