# -*- coding: utf-8 -*-
"""그림 목록: «크기표(8B: 모드·색·주소/8·크기) 바로 뒤 자료(그대로/bz/lz)» 구조를 전 파일에서 찾는다 → work/gfx.pkl
 G=[(파일, 자료 위치, 종류, 끝, 풀린 자료, [(표 위치,모드,색,주소,w,h,길이)])]"""
import sys,glob,os,struct,pickle; sys.path[:0]=['tools']
from bz import unbz
from lz import unlz
SKIP=('ST_','UN_','CLH_','IV_','CLFLAG','LV_','SECR_','A_','H_','ZENFONT','LIVE','SDDRVS')
def ent(d,i):
    m,c,a,s=struct.unpack_from('>4H',d,i); w=(s>>8)*8;h=s&255; k=(m>>3)&7
    if m&~0xf8 or k>5 or not w or w>512 or not h or not(m&0xc0): return None
    return (i,m,c,a*8,w,h,w*h//2 if k<2 else w*h*2 if k==5 else w*h)
def table(d,v):
    r=[];i=v-8
    while i>=0:
        e=ent(d,i)
        if not e: break
        r.append(e); i-=8
    return r[::-1]
def one(f):
    d=open(f,'rb').read(); n=os.path.basename(f); o=[]; done=[]
    V=[v for v in range(8,len(d)-8,2) if ent(d,v-8) and not ent(d,v)]
    V+=[v for v in range(8,len(d)-8,2) if ent(d,v-8) and ent(d,v) and v>=24 and ent(d,v-16)]
    for v in V:                                     # 압축된 것부터
        if any(a<=v<b for a,b in done): continue
        r=table(d,v); hit=None
        for nm in('bz','lz'):
            x,p,e=unbz(d,v,1<<19) if nm=='bz' else unlz(d,v,1,1<<19)
            if e[:1]!='끝' or len(x)<32: continue
            for k in range(len(r)):
                E=max(y[3]+y[6] for y in r[k:])
                if E<=len(x)<=E+64 and min(y[3] for y in r[k:])==0: hit=(v,nm,p,x,r[k:]); break
            if hit: break
        if hit: o.append((n,)+hit); done.append((v,hit[2]))
    for v in V:                                     # 압축 안 된 것
        if any(a<=v<b for a,b in done): continue
        r=table(d,v)
        for k in range(len(r)-1):
            q=r[k:]; E=max(y[3]+y[6] for y in q); s=sorted({(y[3],y[6]) for y in q})
            if q[0][3]==0 and len(s)>1 and all(s[j+1][0]<=s[j][0]+s[j][1]+32 for j in range(len(s)-1)) and v+E<=len(d) and len(set(d[v:v+E]))>6:
                o.append((n,v,'raw',v+E,d[v:v+E],q)); done.append((v,v+E)); break
    return o
def run():
    from concurrent.futures import ProcessPoolExecutor
    fs=[f for f in glob.glob('work/disc/*') if os.path.getsize(f)<9e5 and not os.path.basename(f).startswith(SKIP)]; fs.sort(key=os.path.getsize,reverse=True)
    with ProcessPoolExecutor(14) as ex: G=[g for r in ex.map(one,fs) for g in r]
    pickle.dump(G,open('work/gfx.pkl','wb')); return G
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); G=run(); import collections
    U=set()
    for g in G:
        for y in g[5]: U.add((g[4][y[3]:y[3]+y[6]],y[4],y[5]))
    print(len(G),'그림',sum(len(g[5]) for g in G),'서로 다름',len(U))
    for g in sorted(G): print(g[0],hex(g[1]),g[2],len(g[5]),end=' | ')
