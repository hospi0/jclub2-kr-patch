# -*- coding: utf-8 -*-
from gfxlib import *
import gtr; from gtr import g,CLUB,NAT,CUP
NK=dict(zip(NAT,'사우디아라비아 한국 태국 UAE 쿠웨이트 카타르 중국 이란 이라크 우즈베키스탄 북한 잠비아 남아공 튀니지 모로코 이집트 가나 카메룬 나이지리아 브라질 콜롬비아 멕시코 아르헨티나 칠레 미국 파라과이 우루과이 독일 프랑스 덴마크 체코 스페인 러시아 네덜란드 이탈리아 잉글랜드 포르투갈 불가리아 루마니아 스웨덴 노르웨이 벨기에 스위스 유고슬라비아 폴란드 일본 아랍'.split()))
CK={c:(g(c) or '발렌티아') for c in CLUB}; CK['ジェフユナイテッド']='제프 유나이티드'
CU=dict(zip(CUP,'J리그 1st 스테이지|J리그 2nd 스테이지|스프링 토너먼트|윈터컵|J리그 챔피언십|아시아 윈터리그|아시아 클럽 토너먼트|아시아·아프리카 클럽 선수권|세계 클럽 토너먼트|아프리카 챌린지컵|유럽 챌린지컵|남미 챌린지컵|세계선수권|인터내셔널컵 예선|인터내셔널컵|J리그 올스타|팬 감사 매치|프리시즌 매치|테스트 매치|재팬 풋볼리그|해외 캠프'.split('|')))
C40=[CK[c] for c in CLUB[:40]]; CJ=[CK[c] for c in CLUB[40:57]]
I=dict(slant=.18,spread=.12); U=dict(slant=0,spread=.1)
def run():
    GRP[0]='명령'
    M='일정 진행|오피스|스타디움|연습 지시|미팅|스케줄|클럽 정보|기록·설정'
    cells('CLHOUSE1.BIN',0x8180,64,16,M,align='l',**I)
    cells('CMDSTDM.SPR@0',0x8180,64,16,'일정 진행|오피스|클럽하우스|서포터스 클럽|지역 투자|스타디움 투자|타운 데이터|기록·설정',align='l',H=13,**I)
    cells('CMDSTDM.SPR@0',0xa8b4,32,16,'경기',**U)
    cells('OFFICE1.BIN',0x43180,64,16,'일정 진행|클럽하우스|스타디움|인사|시설|자료실|기록·설정',align='l',**I)
    cells('PRGM_D1.BIN',0x20bb0,64,16,'경기 시작|선수 배치|시스템|DF 타입|전술 변경|승리 프리미엄|상대 팀',edge='all',dark=15,**U)
    GRP[0]='전술'
    W='라인|리베로|스위퍼|공수 균형|공격 중시|수비 중시|존 프레스|카운터'
    cells('PRGM_D1.BIN',0x2dcd0,56,16,W+'|없음|100만|300만|600만|1000만|3000만|5000만|1억',H=12,**I)
    cells('PRGM_D1.BIN',0x48790,16,16,'억',spread=0,slant=.12)
    cells('PRACTICE.SPR@0',0x6e80,72,16,'방침 변경|연습 지시|연습 실행|코치 코멘트|연계력 보기|불참 선수|클럽하우스로',align='l',H=13,**I)
    cells('PRACTICE.SPR@0',0x12a80,56,16,W+'|카운터',H=12,**I)
    R=dict(align='r',H=13,**I)
    auto('PRACTICE.SPR@0',0x2b600,112,134,'패스|드리블|슛|수비|프리킥|러닝|근력 트레이닝|특별 조정',hr=(16, 16),**R)
    auto('PRACTICE.SPR@0',0x2e310,112,84,'FW 적성|MF 적성|DF 적성|GK 적성',hr=(20, 21),**R)
    auto('PRACTICE.SPR@0',0x345b8,112,116,'공수 균형|공격 중시|수비 중시|존 프레스|카운터|리베로|라인 DF',hr=(16, 16),**R)
    auto('PRACTICE.SPR@0',0x36fa0,112,130,'스트라이커|드리블러|찬스 메이커|수비형 MF|센터백|사이드백|공격형 DF|골키퍼',hr=(16, 16),**R)
    auto('PRACTICE.SPR@0',0x39c10,112,84,'FW 연계|MF 연계|DF 연계|GK 연계',hr=(20, 21),**R)
    # 틀 있는 전술판
    def title(P,t,w=64):
        b=np.zeros(P.shape,int); b[4,1:w-1]=10; b[5:16,0]=10; b[5:16,1:w-1]=12; b[5:16,w-1]=14; b[16:]=P[16:]
        if w==63: b[14:16]=P[14:16]; b[14,63:84]=10; b[14,:]=np.where(np.arange(P.shape[1])<63,b[5],np.where(np.arange(P.shape[1])<83,10,0)); 
        kdraw.paint(P,(0,1,w,16 if w==64 else 15),t,bgimg=b,edge='all',dark=15,slant=0,spread=.1,wg=800)
    PK=dict(bg=15,edge='none',dark=15,slant=.18,spread=.12)
    def panel(a,w,h,t,L,x,tw=64,inner=None):
        P=get('PRGM_D1.BIN',a,w,h); title(P,t,tw); m=P!=15
        for (y0,y1),s in L:
            if s=='-': continue
            b=bbox(m[y0:y1,x[0]:x[1]]); kdraw.paint(P,(x[0],y0+b[1],x[1],y0+b[3]),s,**PK)
        put('PRGM_D1.BIN',a,P)
    P=get('PRGM_D1.BIN',0x22690,88,120); title(P,'시스템',63); put('PRGM_D1.BIN',0x22690,P)
    def rows(a,w,h,x,ys):
        P=get('PRGM_D1.BIN',a,w,h); return [(u+ys,v+ys) for u,v in groups(P[ys:h-4,x[0]:x[1]]!=15) if v-u>5]
    X=(4,59)
    panel(0x23b30,64,72,'DF 타입',list(zip(rows(0x23b30,64,72,X,18),['라인','리베로','스위퍼'])),X)
    r=rows(0x24430,64,128,X,18); LOG.append(('전술판줄',r)); panel(0x24430,64,128,'전술 변경',list(zip(r,['공수 균형','공격 중시','수비 중시','존 프레스','카운터','키커 변경'])),X)
    r=rows(0x25430,64,152,X,18); LOG.append(('수당판줄',r)); panel(0x25430,64,152,'승리 프리미엄',list(zip(r,['없음','100만','300만','600만','1000만','3000만','5000만','1억'])),X)
    P=get('PRGM_D1.BIN',0x22190,64,40)
    for (y0,y1),s in zip([(u+4,v+4) for u,v in groups(P[4:36,4:58]!=15) if v-u>5],['경기 보기','결과 보기']): kdraw.paint(P,(4,y0,60,y1),s,area=(5,59),**PK)
    put('PRGM_D1.BIN',0x22190,P)
    P=get('PRGM_D1.BIN',0x48810,144,40); m=P!=15
    for (y0,y1,x0,x1),s,al in(((4,20,5,136),'현재 소지금','l'),((20,36,100,140),'만 엔','r')):
        b=bbox(m[y0:y1,x0:x1]); kdraw.paint(P,(x0+b[0],y0+b[1],x0+b[2],y0+b[3]),s,align=al,**PK)
    put('PRGM_D1.BIN',0x48810,P)
    GRP[0]='순위·일정'
    cells('CLUBRANK.BIN',0x24698,88,16,'지난 순위',align='c',**U); cells('CLUBRANK.BIN',0x24958,40,16,'현재',align='r',**U); cells('CLUBRANK.BIN',0x24a98,32,16,'순위',**U)
    S=dict(slant=.18,spread=.05,edge='se',dark=1,only=None)
    cells('SCH.DAT',0x19038,32,16,'1주|2주|3주|4주',fill=15,lum=None,**S); cells('SCH.DAT',0x19438,48,16,'후반|전반',fill=15,**S)
    cells('SCH.DAT',0x19738,32,16,'전월|익월',fill=15,slant=0,edge='se',dark=1); cells('SCH.DAT',0x19938,56,16,'종료|뒤로|취소',fill=15,**S)
    GRP[0]='이름'
    N=C40+CJ+['-']+[NK[x]+' FC' for x in NAT[:45]]+['일본 대표']+[NK[x]+' 대표' for x in NAT[:45]]+['J-이스트','J-웨스트','콘사도레','브란멜','드림팀','드림팀']
    LOG.append(('NMALL',len(N))); cells('NMALL.AIF',0,72,16,N,H=12,**I)
