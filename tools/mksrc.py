# -*- coding: utf-8 -*-
"""추출 결과 → 번역 원문 묶음 work/src/*.txt (번호<TAB>원문; 줄바꿈=/ 색바꿈 0B=^) + work/master.pkl"""
import pickle,sys,re,collections
sys.path[:0]=['tools','work']
import real
R=pickle.load(open('work/ext.pkl','rb')); W={}; order=[]
def add(cat,f,s):
    if s not in W: W[s]=(cat,f); order.append(s)
SKIP={'BPINFO.DAT','LV_NAME.BIN'}
kana=lambda s:sum('\u3041'<=c<='\u30fc' for c in s)
def esc(s): return ''.join('/' if c=='\n' else '^' if c=='\x0b' else c if c>=' ' else '<%02x>'%ord(c) for c in s)
bad=[]
def okp(s,big):
    if any(c<' ' and c not in '\n\x0b' for c in s): return False
    t=[c for c in s if c>' ']
    if not t: return False
    hw=[c for c in t if '\uff61'<=c<='\uff9f']; fw=[c for c in t if '\u3041'<=c<='\u30fc']; kj=[c for c in t if '\u4e00'<=c<='\u9fff']; a=[c for c in t if c<'\x7f']
    if not(hw or fw or kj): return False
    if hw and re.search(r'(?:^|[^\uff66-\uff9f])[ﾞﾟｧｨｩｪｫｯｬｭｮｰ]|ﾟ[ﾞﾟ]|ﾞ[ﾞﾟ]|[ｱｲｴｵﾅ-ﾉﾏ-ﾝｰ][ﾞﾟ]|[^ｶ-ﾎｳ]ﾞ',s): return False
    if len(hw)+len(fw)+len(kj)<2 and not big: return False
    if len(kj)>=3 and not fw and not hw and len(set(kj))<2: return False
    if a and '%' not in s and '#' not in s and len(a)>len(t)*.7 and not big: return False
    if sum(c.encode('cp932')[0]>=0x99 for c in kj)>len(t)*.34: return False
    return True
for f,(b,g) in R.items():
    if f in SKIP: continue
    for o,(x,p) in sorted(g.items()):
        s=x.decode('cp932'); n=len(g)
        if not okp(s,n>=60) or n<10 and (len(s)<8 or real.sc(s)<.6): bad.append((f,s)); continue
        add('U',f,s)
# 포인터가 안 잡힌 진짜 글
for f,a,n,s in real.C:
    if f in SKIP or f=='ALLWAV.BIN' or f not in R or len(R[f][1])<10: continue
    g=R[f][1]
    if a in g or any((a+k) in g for k in range(1,min(n,8))) or any((a-k) in g and len(g[a-k][0])>k for k in range(1,600)): continue
    add('M',f,s)
towns={s for f in('TOWNSEL.BIN',) for ff,a,n,s in real.C if ff==f and len(s)<9}
pickle.dump((W,order),open('work/master.pkl','wb'))
c=collections.Counter()
for s in order: c[W[s][0],W[s][1],len(s)>=14]+=1
print(len(order),sum(map(len,order)),'버림',len(bad)); B=list(dict.fromkeys(b[1] for b in bad)); print(len(B)); print([b for b in B if len(b)>2][:330])
