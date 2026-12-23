# -*- coding: utf-8 -*-
import pickle
from gfxlib import *
from gfxspec1 import NK,CK,CU,C40,CJ,I,U
from gtr import NAT
G=pickle.load(open('work/guniq.pkl','rb'))
def src(k):
    (b,w,h,m),W=G[k]; f,p,a,_=W[0]; return f'{f}@{p:x}',a,w,h,4 if m<2 else 8
def uni(k,t,box=None,**o):
    n,a,w,h,b=src(k); P=get(n,a,w,h,b); q=box or bbox(P!=0)
    if '^' in t: two(P,t.split('^'),o)
    else: kdraw.paint(P,q,t,**o)
    put(n,a,P,b)
def bar(k,t,y0,y1,H=None,**o):
    """가로 띠 위에 얹힌 글자: 띠를 매끈하게 되살리고 글자만 다시"""
    n,a,w,h,b=src(k); P=get(n,a,w,h,b); B=np.zeros(P.shape,int); x=np.arange(w); yy=np.nonzero((P>0).mean(1)>.85*(P>0).any(0).mean())[0]; y0,y1=int(yy[0]),int(yy[-1])+1; R=P[y0:y1].astype(float)
    ok0=R.min(0)>0; X=np.nonzero(ok0)[0]; x0,x1=X[0],X[-1]+1; v=np.median(R[:,x0:x1],0); u=np.linspace(-1,1,x1-x0); ok=np.ones(len(v),bool)
    for i in range(12): c=np.polyfit(u[ok],v[ok],4); r=np.abs(v-np.polyval(c,u)); ok=r<=max(3,np.percentile(r,60))
    f=np.polyval(c,u); uq=np.unique(P[P>0])
    for y in range(y0,y1):
        g=np.abs(P[y,x0:x1]-f)<=5; z=np.where(g,P[y,x0:x1],uq[np.abs(uq[None]-f[:,None]).argmin(1)]); B[y,x0:x1]=z
    m=P!=B; q=bbox(m[:y0]|False) or bbox(m); xs=np.nonzero(m.any(0))[0]
    ys=np.nonzero((P[:y0]>0).any(1))[0]; top=int(ys[0]); ye=np.nonzero((P[y1:]>0).any(1))[0]; bot=y1+(int(ye[-1])+1 if len(ye) else 0)
    kdraw.paint(P,(int(xs[0]),top,int(xs[-1])+1,bot),t,bgimg=B,edge='se',**o); put(n,a,P,b)
def button(k,t):
    n,a,w,h,b=src(k); P=get(n,a,w,h,b); B=P.copy(); row=get(*src(772))[1]
    for y in range(2,h-1):
        for x in range(1,w): B[y,x]=row[max(1,int(round(x-(y-1)*.5)))]
    B[h-2,1:]=P[h-2,1:]
    kdraw.paint(P,(2,2,w-1,h-2),t,bgimg=B,edge='none',fill=15,dark=15,slant=0,spread=.05,H=11,area=(2,w-1),dy=1); put(n,a,P,b)
def run():
    GRP[0]='기록실'
    N1=dict(slant=.18,spread=.1); N0=dict(slant=0,spread=.05)
    for k,t in((9,'연도 랭킹'),(10,'성적 기록'),(292,'자금과 관객 추이'),(293,'스폰서 상황'),(307,'세계 FW 랭킹'),(308,'국내 득점 랭킹'),(309,'세계 GK 랭킹'),(310,'세계 DF 랭킹'),(311,'세계 MF 랭킹'),(469,'선수 일람'),(470,'명예의 전당 선수')): uni(k,t,align='r',**N1)
    for k,t in((13,'연도'),(14,'순위'),(17,'세계'),(18,'연도 랭킹'),(46,'우승 상금'),(47,'출장 누계'),(48,'우승 횟수'),(49,'우승 클럽'),(50,'예선 통과국'),(51,'억 엔'),(52,'회'),(53,'우승국'),(54,'성적'),(294,'관중 동원 수'),(295,'자금'),(296,'자금과 관객 추이'),(297,'클럽 인기')): uni(k,t,**(N0 if k in(13,14,17,294,295,297) else N1))
    for i in range(18): uni(55+i,f'{i+2}위',slant=.18,spread=.1)
    for k,t in((73,'준우승'),(74,'3회전 탈락'),(75,'2회전 탈락'),(76,'1회전 탈락'),(77,'4강 진출'),(78,'우승'),(79,'예선 돌파'),(80,'이 해에는^참가하지 않음'),(81,'이 해에는^열리지 않음')): uni(k,t,align='l' if k in(80,81) else 'c',**N1)
    J=[]; q=83
    names=C40+list(CU.values())[:19]+CJ[:12]
    names=C40+[CU[c] for c in 'Jリーグ1stステージ Jリーグ2ndステージ スプリングトーナメント ウインターカップ Jリーグチャンピオンシップ アジアウインターリーグ アジアクラブトーナメント アジア・アフリカクラブ選手権 世界クラブトーナメント アフリカチャレンジカップ ヨーロッパチャレンジカップ 南米チャレンジカップ 世界選手権 インターナショナルカップ予選 インターナショナルカップ Jリーグオールスター ファン感謝マッチ プレシーズンマッチ テストマッチ'.split()]+CJ+['-']+[NK[x]+' FC' for x in NAT[:45]]+['일본 대표']+[NK[x]+' 대표' for x in NAT[:45]]+['J-이스트','J-웨스트']
    ks=[k for k in range(83,255) if k not in(155,157)]; assert len(ks)==len(names),(len(ks),len(names))
    o7={}; common([(get(*src(k)),bbox(get(*src(k))!=0)) for k in ks if G[k][0][1]==72],o7)
    for k,t in zip(ks,names):
        if t!='-': uni(k,t,**(dict(o7,H=12) if G[k][0][1]==72 else {}),**N1)
    for k in(267,279): uni(k,'년',**N0)
    for k in(268,280): uni(k,'째',**N0)
    GRP[0]='타이틀'
    for k,t in((485,'스페이스'),(486,'결정'),(487,'취소'),(490,'기호'),(491,'영숫자'),(511,'세이브'),(513,'로드'),(514,'대전용 패스워드'),(599,'실황'),(600,'경기 중 메시지'),(601,'경기 중 이름 표시'),(606,'백업 유틸리티'),(612,'패스워드 등록'),(613,'패스워드 보기'),(614,'패스워드 삭제')): uni(k,t,align='l' if k in(511,513,514,516,599,600,601,606) else 'c',**N1)
    uni(516,'옵션',align='l',fill=[2,2,2,2,4,4,4,4,3,3,3,3],lum=[0,0,226,182,206,16,136,56,170,96,60,190,60,172,60,36],**N1)      # 색 순서가 밝기 순이 아님
    uni(524,'비서 선택',deep=4,**N1)
    for k,t in((531,'참가 멤버 확인'),(533,'드림 클럽 데이터 세이브'),(534,'드림 클럽 데이터 로드'),(535,'클럽 멤버 결정 종료'),(536,'선수명 입력'),(537,'종료'),(538,'개인 패스워드 입력'),(539,'결정')): bar(k,t,8,15,**N1)
    bar(509,'종료',10,17,**N1)
    for k,t in((772,'진행'),(773,'뒤로'),(774,'취소'),(775,'결정'),(776,'중지')): button(k,t)
    KA='아이우에오카키쿠케코사시스세소타치츠테토나니누네노하히후헤호마'; 
    ks=[k for k in range(702,750) if k not in(733,735)]; T=KA+'미무메모야유요라리루레로와워응'; o={}; common([(get(*src(k)),bbox(get(*src(k))!=0)) for k in ks],o); FK=o['fill']
    for k,t in zip(ks,T): uni(k,t,box=(1,1,15,15),H=12,fill=FK,dark=15,**N0)
