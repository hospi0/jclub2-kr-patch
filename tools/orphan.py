# 옮겨진 글 가운데, 원본에서 바로 뒤에 «아무도 직접 가리키지 않는 자료»가 딸린 것 = 머리 주소로 셈하는 표일 수 있음
import sys,pickle,struct,os,re,collections; sys.path[:0]=['tools','work']; import enc
R=pickle.load(open('work/ext.pkl','rb')); T=0; C=collections.Counter()
for f in sorted(os.listdir('work/new_t')):
    if f not in R: continue
    base,g=R[f]; o=open('work/disc/'+f,'rb').read(); n=open('work/new_t/'+f,'rb').read(); L=len(o)
    W=collections.defaultdict(list)
    for i in range(0,L-3,4):
        v=struct.unpack_from('>I',o,i)[0]-base
        if 0<=v<L: W[v].append(i)
    tg=sorted(W); import bisect
    for a,(x,p) in sorted(g.items()):
        if not p: continue
        q=struct.unpack_from('>I',n,p[0])[0]-base
        if q==a: continue
        C['옮김']+=1
        e=a+len(x); nx=tg[bisect.bisect_right(tg,a)] if bisect.bisect_right(tg,a)<len(tg) else L
        tail=o[e:min(nx,e+400)]
        m=re.search(rb'[^\0\xff]',tail)
        if not m: continue
        k=e+m.start(); t=o[k:min(nx,k+44)]
        T+=1; s=t.split(b'\0')[0]
        try: s=s.decode('cp932')
        except: s=t[:12].hex()
        print(f,hex(a),repr(x.decode('cp932'))[:40],'뒤',hex(k-a),repr(s)[:50],'다음참조',hex(nx-a),'덮임' if o[k:nx]!=n[k:nx] else '')
print(C,T)
