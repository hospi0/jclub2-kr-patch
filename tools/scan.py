# -*- coding: utf-8 -*-
"""전 파일 SJIS 문자열(NUL 끝) 검출 → work/scan.tsv (파일,위치,길이,글)"""
import re,os,sys,multiprocessing as mp
R=re.compile(rb'(?:[\x81-\x83\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\xa1-\xdf\x01-\x1f])+')
def good(b):
    try: s=b.decode('cp932')
    except: return None
    j=[c for c in s if '\u3040'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff']; k=[c for c in s if '\u3041'<=c<='\u30fc']
    hw=[c for c in s if '\uff61'<=c<='\uff9f']; ct=[c for c in s if c<' ' and c!='\n']
    if len(ct)>2+len(s)//6: return None
    if len(j)>=2 and len(j)*2>=len(s.strip()) and (len(k)*4>=len(j) or len(j)<=8) and len(set(j))>1: return s
    if len(hw)>=3 and len(hw)*3>=len(s)*2: return s
def one(f):
    d=open('work/disc/'+f,'rb').read(); o=[]
    p=0
    for seg in d.split(b'\0'):   # NUL 로 자른 뒤 끝까지 이어지는 조각만
        if 3<len(seg)<4000:
            m=None
            for m in R.finditer(seg): pass
            if m and m.end()==len(seg) and len(m[0])>3:
                t=good(m[0])
                if t: o.append((f,p+m.start(),len(m[0]),t))
        p+=len(seg)+1
    return o
if __name__=='__main__':
    fs=[f for f in sorted(os.listdir('work/disc')) if not re.search(r'\.(AIF|CPK|DG2|CG|BG|SPR|CRT|PIC)$',f)]
    with mp.Pool(10) as p: A=[x for r in p.map(one,fs) for x in r]
    with open('work/scan.tsv','w',encoding='utf-8',newline='\n') as g:
        for f,a,n,s in A: g.write(f"{f}\t{a:x}\t{n}\t{s!r}\n")
    import collections
    c=collections.defaultdict(lambda:[0,0])
    for f,a,n,s in A: c[f][0]+=1;c[f][1]+=len(s)
    for f,v in sorted(c.items(),key=lambda x:-x[1][1])[:70]: print(f,*v,end=' | ')
    u={s for _,_,_,s in A}; print('\n합계',len(A),'고유',len(u),'글자',sum(map(len,u)))
