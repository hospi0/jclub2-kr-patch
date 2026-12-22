# -*- coding: utf-8 -*-
"""«폭·높이·…·포인터» 크기표를 전 파일에서 찾기 → work/ptab.pkl {파일:[(표위치,w,h,포인터,bpp)]}"""
import sys,glob,os,struct,pickle,numpy as np
from concurrent.futures import ProcessPoolExecutor
L=[(12,0,2,8),(8,0,2,4),(8,4,6,0),(12,4,6,0),(12,8,10,0),(12,4,6,8),(16,0,2,4),(16,0,2,8),(16,0,2,12),(16,4,6,0),(16,8,10,0),(16,8,10,12),(10,0,2,4),(20,0,2,4)]
def one(f):
    d=open(f,'rb').read(); n=len(d)&~1; W=np.frombuffer(d[:n],'>u2').astype(np.int64); R={}
    if len(W)<200: return os.path.basename(f),[]
    P=np.zeros(len(W),np.int64); P[:-1]=W[:-1]<<16|W[1:]
    for s,wo,ho,po in L:
        s//=2; a,b,c=wo//2,ho//2,po//2; N=len(W)-2*s-8
        w=W[a:a+N];h=W[b:b+N];p=P[c:c+N];q=P[c+s:c+s+N]
        ok=(w%8==0)&(w>=8)&(w<=512)&(h>=4)&(h<=256)&(p>0x200000)&(p<0x6100000)&((p<0x300000)|(p>=0x6000000))
        for bpp in(4,8,16):
            z=w*h*bpp//8; g=q-p-z; I=np.nonzero(ok&(g>=0)&(g<32))[0]
            for i in I:
                R[int(i)*2]=(int(i)*2,int(w[i]),int(h[i]),int(p[i]),bpp,s*2,wo,ho,po)
                j=int(i)+s
                w2,h2=int(W[a+j]),int(W[b+j])
                if j*2 not in R and w2%8==0 and 8<=w2<=512 and 4<=h2<=256: R[j*2]=(j*2,w2,h2,int(P[c+j]),bpp,s*2,wo,ho,po)
    return os.path.basename(f),sorted(R.values())
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    fs=[f for f in glob.glob('work/disc/*') if os.path.getsize(f)<3.3e6 and not os.path.basename(f).startswith(('ST_','JFACE','UN_'))]
    with ProcessPoolExecutor(12) as ex: T={n:r for n,r in ex.map(one,fs) if len(r)>=3}
    pickle.dump(T,open('work/ptab.pkl','wb'))
    for n,r in T.items():
        import collections; print(n,len(r),hex(r[0][0]),hex(r[-1][0]),collections.Counter((x[5:],x[4]) for x in r).most_common(2),'ptr',hex(min(x[3] for x in r)),hex(max(x[3] for x in r)))
