# -*- coding: utf-8 -*-
"""오버레이마다 적재 주소를 투표로 정하고, 32비트 포인터가 가리키는 SJIS 문자열을 뽑는다 → work/ext.pkl
{파일:(base,{off:(bytes,[참조 위치])})}"""
import os,re,struct,collections,pickle,sys
import numpy as np
BASES=[0x248000,0x6028000,0x220000,0x60a0000,0x6004000,0x2c8000,0x294000,0x200000,0x606c000,0x60ab000,0x2c4000,0x24a000,0x60c8000,0x6004100]
OK=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\xa1-\xdf\x0a-\x0c\x01-\x08])+\Z')
JP=re.compile(rb'[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\xa6-\xdf]{2}')
def cstr(d,o,lim=1500):
    e=d.find(b'\0',o,o+lim); return None if e<=o else d[o:e]
def isj(b):
    if not b or len(b)<2 or not OK.match(b) or not JP.search(b): return False
    try: s=b.decode('cp932')
    except: return False
    j=[c for c in s if c>='\u3000' and c<'\uff00']; r=sum(c.encode('cp932')[0]>=0x99 for c in j if '\u4e00'<=c<='\u9fff')
    ctl=sum(c<' ' and c!='\n' for c in s)
    return r*3<=max(1,len(j)) and ctl*3<=len(s)
def run(f):
    d=open('work/disc/'+f,'rb').read(); n=len(d)//4
    if n<8: return None
    a=np.frombuffer(d[:n*4],dtype='>u4').astype(np.int64); best=None
    for b in BASES:
        k=np.nonzero((a>=b)&(a<b+len(d)))[0]
        if len(k)<2: continue
        S=collections.defaultdict(list)
        for i in k: S[int(a[i])-b].append(int(i)*4)
        g={o:(cstr(d,o),p) for o,p in S.items()}
        # 문자열 시작은 앞이 0 이어야 한다(진짜 시작)
        g={o:v for o,v in g.items() if isj(v[0]) and (o==0 or d[o-1]==0 or o%4==0 and 0 in d[o-4:o])}
        w=sum(len(v[0]) for v in g.values())
        if best is None or w>best[2]: best=(b,g,w)
    return best and (best[0],best[1]) if best and len(best[1])>=1 else None
if __name__=='__main__':
    import multiprocessing as mp
    fs=[f for f in sorted(os.listdir('work/disc')) if not re.search(r'\.(AIF|CPK|DG2|CG|BG|SPR|CRT|PIC|TXT)$',f)]
    with mp.Pool(10) as p: R=dict(zip(fs,p.map(run,fs)))
    R={k:v for k,v in R.items() if v}; pickle.dump(R,open('work/ext.pkl','wb'))
    U=set()
    for f,(b,g) in sorted(R.items(),key=lambda x:-len(x[1][1])):
        U|={v[0] for v in g.values()}; print(f,hex(b),len(g),sum(len(v[0]) for v in g.values()),end=' | ')
    print('\n고유',len(U),sum(len(x.decode('cp932')) for x in U))
