# -*- coding: utf-8 -*-
"""원문 문자열 → 번역(제어문자 포함, 줄바꿈 전) 조회. ko(s) → (글, 종류) 또는 None"""
import json,re,sys,glob
sys.path[:0]=['tools','work']
from auto import auto
import kana,unicodedata
from units import sents
J=lambda n:json.load(open(f'trans/{n}.json',encoding='utf8'))
def load(p):
    o={}
    for f in sorted(glob.glob(p)):
        for l in open(f,encoding='utf8'):
            m=re.match(r'(\d+) (.*)',l.rstrip('\n'))
            if m: o[int(m[1])]=m[2]
    return o
def unesc(t): return re.sub(r'<([0-9a-f]{2})>',lambda m:chr(int(m[1],16)),t).replace('|','\n').replace('^','\x0b')
SRC=J('src'); KS=load('trans/ko/s?.txt'); KS[755]=KS.get(755) or KS[172]; UN=J('units'); KU=load('trans/ko/u*.txt')
UN=[x if isinstance(x,str) else x[-1] for x in UN]
SH={}; 
for i,(k,f,s) in enumerate(SRC[:1785]):
    if i in KS: SH.setdefault(s,unesc(KS[i]))
FOR={SRC[i][2] for i in range(1056,1227)}
UU={UN[i]:unesc(t) for i,t in KU.items()}
SKIPU={4888,4889,4890,4893,4895,4896,4897,4898,4899,4902,4984}
LONG={s for k,f,s in SRC[1785:]}
def foreign(s):
    t=s.strip(' '); 
    return kana.conv(unicodedata.normalize('NFKC',t))
def ko(s):
    if s in SH: return SH[s],'short'
    if s in FOR: return foreign(s),'foreign'
    r=auto(s)
    if r: return r,'auto'
    us=sents(s)
    if all(u in UU or not u.strip() for u in us): return [UU.get(u,u) for u in us],'long'
    return None
from auto import town,NM,person
TF={'GMBOOT.BIN','TITLE.BIN','NEWS.BIN','RECSETUP.BIN','PREGAME.BIN','TOWNSEL.BIN'}
KANA=re.compile(r'[ぁ-んァ-ヶーｦ-ﾟ・ .Ａ-Ｚ]+')
SAMPLE=('、。」ー…','あいうえおかき','ｱｰﾍﾟﾊﾞ')
EX={'\x02\x08\x04データのチェック中です。':'\x02\x08\x04데이터를 확인하고 있습니다.','しつこいﾏｰｸ':'끈질긴 마크','ﾊﾝｸﾞﾘｰ':'헝그리','ＩＱ300':'IQ300','きれやすい':'욱하는 성격','ひげおやじ':'콧수염 아저씨','おげろっちょ':'으웩이','ﾎﾟｼﾞｼｮﾝ':'포지션','ﾀｲﾌﾟ':'타입','シュート':'슛','パス':'패스','ドリブル':'드리블','ディフェンス':'수비','ｼｮｰﾄﾊﾟｽ':'짧은 패스','ｺﾞｰﾙﾏｼﾝ':'골 머신','ｷﾝｸﾞ':'킹','うんち':'응가','ｲﾃﾞﾝﾘﾝｸﾞ':None,'ﾄﾛﾋﾞｯﾁ':None}
def ko2(s,f):
    if s.startswith(SAMPLE): return None
    if s in EX: return (EX[s],'ex') if EX[s] else None
    r=ko(s)
    if r: return r
    m=re.match(r'([\x01-\x1f]+)(.+)$',s,re.S)
    if m:
        r=ko(m[2])
        if r and r[1]!='long': return m[1]+r[0],r[1]
    if f in TF:
        r=town(s)
        if r: return r,'town'
    if f in('PL_CHECK.BIN','PL_EDIT.BIN') and len(s)>1 and KANA.fullmatch(s): return foreign(s),'nick'
    # 앞 찌꺼기 + 아는 글
    for i,t in ((4984,'\x06\tUﾘ昨年一年間に行われた\n公式戦の結果を確認します。'),):
        if s==t: return [s[:4]+'작년 한 해 동안 열린 공식전 결과를 확인합니다.'],'long'
    if s=="'\x0c4方向ボタンの上下で参照する選手を選びます。": return ["'\x0c4방향 버튼 위아래로 참조할 선수를 고릅니다."],'long'
    return None
from auto import SUR as SURN,GIV as GIVN,SUF as SUFT,TOWN
TOWN['浦和']='우라와'
EX.update({'荒波 五郎':'아라나미 고로','立花 恵美':'타치바나 에미','竹中 美穂':'타케나카 미호','%d億':'%d억','%d万':'%d만','%d兆':'%d조','東海':'토카이','00万':'00만','。\\n':'.\\n','、\\n':',\\n','！\\n':'!\\n'})

EX.update({'ﾀﾞ･ｼﾙﾊﾞ':'다 실바','呂比須':'로페스','ﾗﾓｽ 瑠偉':'라모스','ｼﾞｮﾝ 大田':'존 오타','ｻﾑ 菊地':'샘 키쿠치','岩村 貴久':'이와무라','前線の魔術士':'전선의 마술사','鉄壁のﾃﾞｨﾌｪﾝｽ':'철벽 수비','ﾃﾞｨﾌｪﾝｽの指令塔':'수비의 사령탑','闘牛師':'투우사','ｾｸｼｰﾀﾞｲﾅﾏｲﾄ':'섹시 폭탄','ﾅｽﾁｭﾈｱｺﾊﾞ':'나스추네아','ﾄﾞﾗｺﾞﾐﾚｽｸ':'드라고미레','ﾗﾄﾞｻｳﾞｨﾚﾋﾞｯﾁ':'라도사블레비','ﾋﾟｯﾁの支配人':'피치의 지배인'})
SURN.setdefault('岩村','이와무라')
