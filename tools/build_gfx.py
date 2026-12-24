# -*- coding: utf-8 -*-
"""그림 글자 넣기: work/rec.pkl(조각 원본→새) 을 모든 파일·압축 안 사본까지 바꿔 work/new/ 에 저장"""
import os,sys,pickle,collections,shutil; sys.path[:0]=['tools']
import numpy as np
from bz import unbz; from lz import unlz; import pack
Z=pickle.load(open('work/comp.pkl','rb')); REC=pickle.load(open('work/rec.pkl','rb')); SKIP={'STAFF.BIN'}
def solid(b): a=np.frombuffer(b,np.uint8); return (a!=np.bincount(a).argmax()).sum()>=14
def main(part=0,parts=1):
    own=collections.defaultdict(list); M=collections.OrderedDict(); con=0
    for r in REC:
        n,a,w,h,bpp,o,b,g=r; own[n].append(r)
        if solid(o):
            if o in M and M[o]!=b: con+=1
            M.setdefault(o,b)
    print('조각',len(REC),'서로 다른 원본',len(M),'번역 갈림',con)
    # 첫 32바이트(무늬 있는 자리) 열쇠로 빠르게 찾기
    K=collections.defaultdict(list)
    for o in sorted(M,key=len,reverse=True):
        a=np.frombuffer(o,np.uint8); best=max(range(0,max(1,len(o)-15),8),key=lambda i:len(set(o[i:i+16]))); K[o[best:best+16]].append((best,o))
    import re
    KS=list(K); 
    def apply(name,org,cur):
        out=bytearray(cur); n=0; base=np.frombuffer(org,np.uint8); done=np.zeros(len(org),bool)
        for _,a,w,h,bpp,o,b,g in own.get(name,[]):
            assert org[a:a+len(o)]==o,(name,hex(a)); x=np.frombuffer(o,np.uint8)!=np.frombuffer(b,np.uint8)
            for i in np.nonzero(x)[0]: out[a+int(i)]=b[int(i)]
            done[a:a+len(o)]|=True; n+=1
        c=0
        for key in KS:
            p=org.find(key)
            while p>=0:
                for off,o in K[key]:
                    s=p-off
                    if s>=0 and org[s:s+len(o)]==o and not done[s:s+len(o)].any():
                        b=M[o]
                        for i in np.nonzero(np.frombuffer(o,np.uint8)!=np.frombuffer(b,np.uint8))[0]: out[s+int(i)]=b[int(i)]
                        done[s:s+len(o)]=True; c+=1; LOG[name].append((s,len(o)))
                p=org.find(key,p+1)
        return bytes(out),n,c
    LOG=collections.defaultdict(list); bad=[]; tot=0; copies=0
    for f in sorted(os.listdir('work/disc'),key=lambda x:-os.path.getsize('work/disc/'+x))[part::parts]:
        p='work/disc/'+f
        if not os.path.isfile(p) or f in SKIP or os.path.getsize(p)>9e6 or f.endswith('.CPK'): continue
        org=open(p,'rb').read(); q='work/new_t/'+f; cur=open(q,'rb').read() if os.path.exists(q) else org; assert len(cur)==len(org)
        new,n,c=apply(f,org,cur); copies+=c; tot+=n
        for a,e,x,k in Z.get(f,[]):
            nm=f'{f}@{a:x}'; y,n2,c2=apply(nm,x,x)
            if y==x: continue
            chk=(unbz(org,a) if k=='bz' else unlz(org,a))
            if nm not in own and not (chk[2][:1]=='끝' and chk[0]==x): print('거짓 압축?',nm,c2,chk[2]); continue
            tot+=n2; copies+=c2; z=(pack.bz if k=='bz' else pack.lz)(y); assert (unbz if k=='bz' else unlz)(z)[0]==y
            if len(z)>e-a: bad.append((nm,len(z),e-a)); print('넘침',nm,len(z),e-a); continue
            assert new[a:e]==org[a:e],(nm,[hex(i) for i in range(a,e) if new[i]!=org[i]][:20],[(hex(s),l) for s,l in LOG[f] if s<e and s+l>a]); new=new[:a]+z+new[a+len(z):]
        if new!=org: open('work/new/'+f,'wb').write(new)
    print('제자리',tot,'사본',copies,'바뀐 파일',len(os.listdir('work/new')),'넘침',len(bad)); pickle.dump(dict(LOG),open(f'work/copies{part}.pkl','wb'))
if __name__=='__main__':
    if len(sys.argv)>1: main(int(sys.argv[1]),int(sys.argv[2])); sys.exit()
    import subprocess; os.makedirs('work/new',exist_ok=True)
    for f in os.listdir('work/new'): os.remove('work/new/'+f)
    P=[subprocess.Popen([sys.executable,__file__,str(i),'10']) for i in range(10)]; r=[p.wait() for p in P]; assert not any(r),r
    for f in os.listdir('work/new_t'): assert os.path.exists('work/new/'+f),f
    print('끝',len(os.listdir('work/new')))
    subprocess.check_call([sys.executable,"tools/twin.py"])   # SCH2.DAT = SCH.DAT
