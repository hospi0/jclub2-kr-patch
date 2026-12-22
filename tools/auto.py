# -*- coding: utf-8 -*-
"""사전으로 끝나는 글(이름·지명·나라·가나)의 자동 번역. auto(s) → 한글 또는 None"""
import re,unicodedata,sys
sys.path[:0]=['tools','work']
from kana import conv
def D(p): return dict(x.split('=',1) for x in open('trans/ko/'+p,encoding='utf-8').read().split())
SUR=D('surnames.txt'); GIV=D('given.txt'); TOWN=D('towns.txt')
NAT=dict(x.split('=') for x in '''ｻｳｼﾞｱﾗﾋﾞｱ=사우디 韓国=한국 ﾀｲ=태국 ｱﾗﾌﾞ=아랍 ｸｳｪｰﾄ=쿠웨이트 ｶﾀｰﾙ=카타르 中国=중국 ｲﾗﾝ=이란 ｲﾗｸ=이라크 ｳｽﾞﾍﾞｷｽﾀﾝ=우즈벡 北朝鮮=북한 ｻﾞﾝﾋﾞｱ=잠비아 南ｱﾌﾘｶ=남아공 南アフリカ=남아공 ﾁｭﾆｼﾞｱ=튀니지 ﾓﾛｯｺ=모로코 ｴｼﾞﾌﾟﾄ=이집트 ｶﾞｰﾅ=가나 ｶﾒﾙｰﾝ=카메룬 ﾅｲｼﾞｪﾘｱ=나이지리아 ﾌﾞﾗｼﾞﾙ=브라질 ｺﾛﾝﾋﾞｱ=콜롬비아 ﾒｷｼｺ=멕시코 ｱﾙｾﾞﾝﾁﾝ=아르헨 ﾁﾘ=칠레 ｱﾒﾘｶ=미국 ﾊﾟﾗｸﾞｱｲ=파라과이 ｳﾙｸﾞｱｲ=우루과이 ﾄﾞｲﾂ=독일 ﾌﾗﾝｽ=프랑스 ﾃﾞﾝﾏｰｸ=덴마크 ﾁｪｺ=체코 ｽﾍﾟｲﾝ=스페인 ﾛｼｱ=러시아 ｵﾗﾝﾀﾞ=네덜란드 ｲﾀﾘｱ=이탈리아 ｲﾝｸﾞﾗﾝﾄﾞ=잉글랜드 ﾎﾟﾙﾄｶﾞﾙ=포르투갈 ﾌﾞﾙｶﾞﾘｱ=불가리아 ﾙｰﾏﾆｱ=루마니아 ｽｳｪｰﾃﾞﾝ=스웨덴 ﾉﾙｳｪｰ=노르웨이 ﾍﾞﾙｷﾞｰ=벨기에 ｽｲｽ=스위스 ﾕｰｺﾞｽﾗﾋﾞｱ=유고 ﾎﾟｰﾗﾝﾄﾞ=폴란드 ｵｰｽﾄﾗﾘｱ=호주 ｵｰｽﾄﾘｱ=오스트리아 ｽﾛﾍﾞﾆｱ=슬로베니아 ﾊﾟﾅﾏ=파나마 ｸﾛｱﾁｱ=크로아티아 ﾎﾞﾘﾋﾞｱ=볼리비아 ｺｰﾄｼﾞﾎﾞﾜﾙ=코트디 ﾏｹﾄﾞﾆｱ=마케도니아 日本=일본 ﾍﾟﾙｰ=페루 ｳｸﾗｲﾅ=우크라이나 ﾊﾝｶﾞﾘｰ=헝가리 ｽﾛﾊﾞｷｱ=슬로바키아 ﾄﾙｺ=터키 ｷﾞﾘｼｬ=그리스 ｱﾙｼﾞｪﾘｱ=알제리 ｼﾞｬﾏｲｶ=자메이카 南米=남미'''.split())
PRE={'東京都':'토쿄도','京都府':'쿄토부','大阪府':'오사카부','北海道':'홋카이도'}
for k in '青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄'.split():
    v={'茨城':'이바라키','埼玉':'사이타마','神奈川':'카나가와','兵庫':'효고','島根':'시마네','愛媛':'에히메'}.get(k) or TOWN[k]
    PRE[k+'県']=v+'현'
NM=re.compile(r'^(.{0,2}?)([^\x00-\x7f]{1,5}) ([^\x00-\x7f]{1,4})$',re.S)
MAXN=12
def person(s,mx=MAXN):
    a,b=s.split(' ')
    if a not in SUR or b not in GIV: return None
    if a=='大空' : pass
    r=SUR[a]+' '+GIV[b]
    return r if len(r)*2-1<=mx else SUR[a]
SUF={'市':'시','郡':'군','区':'구','町':'마치','島':'섬','県':'현','府':'부','都':'도','村':'무라'}
def town(s):
    if s in TOWN: return TOWN[s]
    if s[:-1] in TOWN and s[-1] in SUF: return TOWN[s[:-1]]+SUF[s[-1]]
def pad(s,r):
    """앞뒤 공백으로 맞춘 칸이면 같은 바이트 폭으로 가운데/왼쪽 맞춤"""
    n=len(s.encode('cp932')); L=len(s)-len(s.lstrip(' ')); T=len(s)-len(s.rstrip(' '))
    w=lambda t:sum(1 if ord(c)<128 else 2 for c in t)
    g=n-w(r)
    if g<0: return r
    if L and T: a=g//2; return ' '*a+r+' '*(g-a)
    if L: return ' '*g+r
    if T: return r+' '*g
    return r
def auto(s,kind=None):
    t=s.strip(' ')
    if not t: return None
    if t in PRE: return pad(s,PRE[t])
    if t in NAT: return pad(s,NAT[t])
    for x,y in(('FC','FC'),('代表','대표')):
        if t.endswith(x) and t[:-len(x)] in NAT: return pad(s,NAT[t[:-len(x)]]+y)
    if kind=='name' and re.fullmatch('[ァ-ヶぁ-んー・ 　.]+',unicodedata.normalize('NFKC',t)): return pad(s,conv(t))
    r=town(t)
    if r and kind in('town','town2'): return pad(s,r)
    if ' ' in t and t.count(' ')==1:
        r=person(t)
        if r: return pad(s,r)
    return None
