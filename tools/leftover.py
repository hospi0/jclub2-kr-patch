# -*- coding: utf-8 -*-
"""원문 그대로 남은 글 전수: 원본과 새 판이 같은 SJIS 글 가운데, 앞뒤 64바이트 안에 «우리가 바꾼 글»이 있거나 같은 원문이 다른 곳에서 번역된 것.
첫 바이트가 앞 코드와 붙어 추출이 건너뛴 묶음 첫 글을 잡는다(2026-12-23 홋카이도)."""
import re,os,glob,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.stdout.reconfigure(encoding='utf-8')
P=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\n]){2,}\x00')
def ok(s):
    j=[c for c in s if ord(c)>255]; return len(j)>=2 and all('\u3000'<=c<='\u30ff' or '\u4e00'<=c<='\u9fff' or '\uff00'<=c<='\uffef' or c in '…―−×○●△▲☆★→←↑↓％' for c in j) and len(j)*2>=len(s.strip())
def scan(D):
    R=[]
    for p in sorted(glob.glob('work/disc/*')):
        n=os.path.basename(p); q=D+'/'+n
        if not os.path.exists(q): continue
        a,b=open(p,'rb').read(),open(q,'rb').read()
        if a==b or len(a)!=len(b): continue
        for m in P.finditer(a):
            s,e=m.span()
            for k in (0,1,2,3):          # 앞 코드가 붙은 만큼 떼어 보기
                try: t=a[s+k:e-1].decode('cp932')
                except UnicodeDecodeError: continue
                if ok(t): break
            else: continue
            if a[s+k:e]!=b[s+k:e]: continue
            near=any(x!=y for x,y in zip(a[max(0,s-64):e+64],b[max(0,s-64):e+64]))
            if near: R.append((n,s+k,t))
    return R
if __name__=='__main__':
    R=scan(sys.argv[1] if len(sys.argv)>1 else 'work/new_t'); print(len(R))
    for r in R: print(r[0],hex(r[1]),repr(r[2]))
