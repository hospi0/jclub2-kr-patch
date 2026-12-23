# -*- coding: utf-8 -*-
"""새턴 크기표(8바이트: 0/속성, 색, 자리/8, 폭/8<<8|높이)를 전 파일(압축 푼 것 포함)에서 찾기 → work/sprtab.pkl
 앞 칸 자리+크기(4비트 또는 8비트) = 뒤 칸 자리 인 것이 3칸 이상 이어지면 표로 봄. --check: 그림 단계가 표를 덮었는지"""
import sys,glob,os,pickle,struct; sys.path[:0]=['tools']
import numpy as np
def scan(d):
    n=len(d)&~1; W=np.frombuffer(d[:n],'>u2').astype(int); R=[]
    if len(W)<16: return R
    N=len(W)-8; A,O,S=W[:N],W[2:N+2],W[3:N+3]; O2,S2,A2=W[6:N+6],W[7:N+7],W[4:N+4]; w,h=(S>>8)*8,S&255
    ok=(A<0x400)&(A2<0x400)&(w>=8)&(w<=504)&(h>=4)&(((S2>>8)>0)&((S2>>8)<64)&((S2&255)>=4)); z=np.zeros(N,int)
    for b in(4,8):
        g=(O2-O)*8-w*h*b//8; z[ok&(g>=0)&(g<8)&(w*h>=128)]=b
    I=set(np.nonzero(z)[0].tolist()); used=set()
    for i in sorted(I):
        if i in used: continue
        L=[i]; j=i
        while j+4 in I: j+=4; L.append(j)
        used|=set(L); L.append(j+4)
        if len(L)>=3: R.append((i*2,[(int(W[k+1]),int(W[k+2])*8,int(W[k+3]>>8)*8,int(W[k+3]&255),int(z[k]) if k in I else int(z[L[-2]])) for k in L]))
    return R
def files():
    Z=pickle.load(open('work/comp.pkl','rb')); F={}
    for p in sorted(glob.glob('work/disc/*')):
        n=os.path.basename(p)
        if os.path.getsize(p)<3.3e6: F[n]=open(p,'rb').read()
        for a,e,x,k in Z.get(n,[]): F[f'{n}@{a:x}']=bytes(x)
    return F
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); F=files(); T={n:r for n,d in F.items() if (r:=scan(d))}; pickle.dump(T,open('work/sprtab.pkl','wb'))
    print('표 있는 자료',len(T),'표',sum(map(len,T.values())),'그림',sum(len(l) for r in T.values() for _,l in r))
    R=pickle.load(open('work/rec.pkl','rb')); G={}
    for r in R: G.setdefault(r[0],[]).append((r[1],r[1]+len(r[5]),r[7]))
    for i in range(10):
        for k,v in pickle.load(open(f'work/copies{i}.pkl','rb')).items(): G.setdefault(k,[]).extend((a,a+l,'사본') for a,l in v)
    bad=0
    for n,r in T.items():
        for a,l in r:
            for x,e,g in G.get(n,[]):
                if x<a+len(l)*8 and e>a: bad+=1; print('⛔ 표를 덮음',n,hex(a),len(l),'그림',hex(x),hex(e),g)
    print('덮인 표',bad)
