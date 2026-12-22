# -*- coding: utf-8 -*-
"""그림 조각 읽기·글자 바꾸기 모음. REC=[(자료이름,위치,폭,높이,bpp,원본바이트,새바이트,묶음)]"""
import pickle,numpy as np,sys; sys.path[:0]=['tools']
import kdraw
Z=pickle.load(open('work/comp.pkl','rb')); _c={}; REC=[]; LOG=[]; GRP=['']
def data(n):
    if n not in _c:
        if '@' in n: f,p=n.split('@'); p=int(p,16); _c[n]=next(x for a,e,x,k in Z[f] if a==p)
        else: _c[n]=open('work/disc/'+n,'rb').read()
    return _c[n]
def get(n,a,w,h,bpp=4):
    b=data(n)[a:a+w*h*bpp//8]; B=np.frombuffer(b,np.uint8)
    if bpp==4: B=np.stack([B>>4,B&15],1).ravel()
    return B.reshape(h,w).astype(int).copy()
def put(n,a,P,bpp=4):
    h,w=P.shape; Q=P.astype(np.uint8)
    if bpp==4: Q=Q.ravel(); Q=(Q[0::2]<<4|Q[1::2]).astype(np.uint8)
    b=Q.tobytes(); o=data(n)[a:a+len(b)]
    assert len(o)==len(b),(n,hex(a))
    if o!=b: REC.append((n,a,w,h,bpp,o,b,GRP[0]))
def bbox(m):
    y=np.nonzero(m.any(1))[0]; x=np.nonzero(m.any(0))[0]
    return (int(x[0]),int(y[0]),int(x[-1])+1,int(y[-1])+1) if len(y) else None
def common(L,o):
    """여러 칸의 줄별 색을 모아 가운데값(글자마다 들쭉날쭉하지 않게). L=[(배열,상자)]"""
    if 'fill' in o or len(L)<4 or 'bgimg' in o: return
    R=[];bg=o.get('bg',0)
    for S,b in L:
        q=S[b[1]:b[3],b[0]:b[2]]; m=q!=bg; d=int(q[m].max()); f=kdraw.rowfill(q[:-1],m[:-1],d); R.append(np.interp(np.linspace(0,1,16),np.linspace(0,1,len(f)),f))
    o['fill']=np.median(R,0)
def cells(n,a,w,h,T,bpp=4,step=None,pad=True,**o):
    """같은 크기 조각이 줄지어 있음. T='글|글|-|…' ('-'=그대로)"""
    st=step or w*h*bpp//8; T=T.split('|') if isinstance(T,str) else T; L=[]
    for i,t in enumerate(T):
        if t not in('-',None) and '^' not in t:
            P=get(n,a+i*st,w,h,bpp); b=bbox(P!=o.get('bg',0))
            if b: L.append((P,b))
    common(L,o)
    for i,t in enumerate(T):
        if t in('-',None): continue
        P=get(n,a+i*st,w,h,bpp); bg=o.get('bg',0); b=bbox(P!=bg)
        if not b: LOG.append((n,hex(a+i*st),t,'빈칸')); continue
        k=dict(o); 
        if '^' in t:                       # 두 줄
            two(P,t.split('^'),k); put(n,a+i*st,P,bpp); continue
        if o.get('full'): b=(0,b[1],w,b[3]); k.pop('full')
        kdraw.paint(P,b,t,**k); put(n,a+i*st,P,bpp)
def groups(m,gap=1):
    r=m.any(1); g=[];i=0;h=len(r)
    while i<h:
        if r[i]:
            j=i
            while j<h and r[j:j+gap].any(): j+=1
            g.append((i,j)); i=j
        else: i+=1
    return g
def two(P,ts,k):
    bg=k.get('bg',0); g=groups(P!=bg); g=[x for x in g if x[1]-x[0]>4]
    if len(g)!=len(ts):
        b=bbox(P!=bg); n=len(ts); H=(b[3]-b[1])/n; g=[(round(b[1]+i*H),round(b[1]+(i+1)*H)) for i in range(n)]
    full=k.pop('full',0); q=bbox(P!=bg); k.setdefault('area',(q[0],q[2]))
    for (y0,y1),t in zip(g,ts):
        b=bbox(P[y0:y1]!=bg); kdraw.paint(P,(0 if full else b[0],y0,P.shape[1] if full else b[2],y1),t,**k)
def phase(n,a,w,h,bpp=4,bg=0):
    P=get(n,a,w,h,bpp); m=(P!=bg).any(0); 
    if m.all(): return 0
    d=np.concatenate([m,m]); best=(0,0);i=0
    while i<w:
        if not d[i]:
            j=i
            while j<2*w and not d[j]: j+=1
            best=max(best,(min(j-i,w),i)); i=j
        else: i+=1
    r=(best[1]+best[0]//2)%w; return r-r%(2 if bpp==4 else 1)
def lines(n,a,w,h,T,bpp=4,reg=None,bg=0,roll=False,minh=5,gap=1,blocks=0,H=None,**o):
    """세로로 여러 줄이 든 그림: 줄을 찾아 차례로 바꿈. roll=이음매를 빈 열로 맞춤. blocks>0 이면 줄 안에서 그 틈으로 덩이 나눔"""
    if roll: r=phase(n,a,w,h,bpp,bg); a+=r*bpp//8
    P=get(n,a,w,h,bpp); x0,y0,x1,y1=reg or (0,0,w,h); m=P[y0:y1,x0:x1]!=bg
    B=[]
    for u,v in groups(m,gap):
        if v-u<minh: continue
        if blocks:
            for p,q in groups(m[u:v].T,blocks):
                c=bbox(m[u:v,p:q]); B.append((x0+p,y0+u+c[1],x0+q,y0+u+c[3]))
        else: c=bbox(m[u:v]); B.append((x0+c[0],y0+u,x0+c[2],y0+v))
    T=T.split('|') if isinstance(T,str) else T
    if len(B)!=len(T): LOG.append((n,hex(a),f'줄 {len(B)}≠글 {len(T)}',B)); return
    for b,t in zip(B,T):
        if t=='-': continue
        k=dict(o); k['bg']=bg
        if H: k['H']=H
        kdraw.paint(P,b,t,**k)
    put(n,a,P,bpp); return a,B
def boxes(n,a,w,h,L,bpp=4,**o):
    """L=[(x0,y0,x1,y1,글,옵션)]"""
    P=get(n,a,w,h,bpp)
    for q in L: k=dict(o); k.update(q[5] if len(q)>5 else {}); kdraw.paint(P,q[:4],q[4],**k)
    put(n,a,P,bpp)
def stack(n,near,w,pitch,T,bpp=4,vr=None,H=None,sharefill=True,**o):
    """같은 간격으로 쌓인 줄: near 근처에서 옆·위 이음매가 비는 시작을 찾아 줄마다 바꿈"""
    T=T.split('|') if isinstance(T,str) else T; N=len(T); rb=w*bpp//8
    r=phase(n,near,w,pitch*N,bpp); best=None
    for v in range(-(pitch//2),pitch//2) if vr is None else vr:
        a=near+r*bpp//8+v*rb
        if a<0 or a+rb*pitch*N>len(data(n)): continue
        P=get(n,a,w,pitch*N,bpp); k=(P!=0).sum(1)
        c=k[::pitch].sum()+k[pitch-1::pitch].sum()*.5+abs(v)*.01+(0 if k[:pitch].any() else 999)
        if best is None or c<best[0]: best=(c,a)
    a=best[1]; P=get(n,a,w,pitch*N,bpp)
    if best[0]>6: LOG.append((n,hex(a),'이음매 잉크',round(best[0],1)))
    for i,t in enumerate(T):
        if t in('-',None): continue
        S=P[i*pitch:(i+1)*pitch]
        if '^' in t: two(S,t.split('^'),dict(o)); continue
        b=bbox(S!=0)
        if not b: LOG.append((n,hex(a),i,t,'빈칸')); continue
        k=dict(o)
        if H: k['H']=H
        kdraw.paint(S,b,t,**k)
    put(n,a,P,bpp); return a
def auto(n,a,w,h,T,hr=(13,17),bpp=4,H=None,xs=None,**o):
    """빈 줄 없이 붙어 쌓인 글자 줄: 잉크가 가장 적은 경계로 N 줄을 나눔"""
    T=T.split('|') if isinstance(T,str) else T; N=len(T)
    P=get(n,a,w,h,bpp); c=(P!=0).sum(0).astype(float); s=[c[i]*1.5+c[i-1]+c[(i+1)%w]*.3 for i in range(w)]; r=int(np.argmin(s)); r-=r%(8//bpp) if bpp<8 else 0
    a+=r*bpp//8; P=get(n,a,w,h,bpp); k=(P!=0).sum(1).astype(float); K=np.concatenate([[0],k,[0]]); ct=np.concatenate([[0],np.cumsum(k)])
    bc=lambda y:min(K[y],K[y+1])*2+max(K[y],K[y+1])*.5
    INF=1e9; D=[{y:(bc(y)+ct[y]*.05,None) for y in range(h+1)}]
    for i in range(N):
        d={}
        for y,(c0,_) in D[-1].items():
            for q in range(hr[0],hr[1]+1):
                z=y+q
                if z<=h:
                    v=c0+bc(z)+abs(q-sum(hr)/2)*.8
                    if v<d.get(z,(INF,))[0]: d[z]=(v,y)
        D.append(d)
    z=min(D[-1],key=lambda y:D[-1][y][0]+(ct[h]-ct[y])*.05); B=[z]
    for i in range(N,0,-1): z=D[i][z][1]; B.append(z)
    B=B[::-1]; cut=[int(min(K[y],K[y+1])) for y in B]
    LOG.append((n,hex(a),w,'경계',B,'잉크',cut,'옆',int(c[r])))
    common([(P[u:v],bbox(P[u:v]!=0)) for u,v,t in zip(B,B[1:],T) if t not in('-',None) and '^' not in t and P[u:v].any()],o)
    for u,v,t in zip(B,B[1:],T):
        if t in('-',None): continue
        S=P[u:v]
        if '^' in t: two(S,t.split('^'),dict(o)); continue
        b=bbox(S!=0); k=dict(o)
        if H: k['H']=H
        kdraw.paint(S,xs and (xs[0],b[1],xs[1],b[3]) or b,t,**k)
    put(n,a,P,bpp)
GEO={}
def plate(n,a,w,h,t,y0=44,thr=0x58,geo=None,save=None,dx=0,**o):
    """물체 받침 앞면의 검은 명패(비스듬한 것 포함): 바탕만 남기고 글자를 다시 새김"""
    P=get(n,a,w,h,8); Q=P[y0:]; D=(Q>0)&(Q<thr)
    # 가장 큰 어두운 덩이의 가로 범위
    c=D.sum(0)>=3; best=(0,0);i=0
    while i<w:
        if c[i]:
            j=i;gap=0
            while j<w and (c[j] or gap<4): gap=0 if c[j] else gap+1; j+=1
            j-=gap
            best=max(best,(j-i,i)); i=j+1
        else: i+=1
    L,x=best
    if geo: x,L=GEO[geo][:2]; x+=dx
    if L<14: LOG.append((n,hex(a),'명패 못 찾음')); return
    xs=np.arange(x,x+L); tp=np.array([np.nonzero(D[:,k])[0][0] if D[:,k].any() else np.nan for k in xs],float); bt=np.array([np.nonzero(D[:,k])[0][-1] if D[:,k].any() else np.nan for k in xs],float)
    def fit(v,sel):
        ok=~np.isnan(v)
        for _ in range(4): c_=np.polyfit(xs[ok],v[ok],1); r=v-np.polyval(c_,xs); ok=~np.isnan(v)&(np.abs(r)<1.6 if sel else np.abs(r)<1.6)&(np.abs(r)<1.6)
        return c_
    # 위 가장자리는 위쪽 값, 아래는 아래쪽 값이 많은 쪽
    mt=np.nanpercentile(tp,20); mb=np.nanpercentile(bt,80); tp[np.abs(tp-np.nanmedian(tp))>2.5]=np.nan; bt[np.abs(bt-np.nanmedian(bt))>2.5]=np.nan
    if geo: ct,cb=[np.array([c[0],c[1]-c[0]*dx]) for c in GEO[geo][2:]]
    else: ct=fit(tp,0); cb=fit(bt,1)
    T=np.polyval(ct,xs); B=np.polyval(cb,xs)
    if save: GEO[save]=(x,L,ct,cb); return
    if geo: T=np.polyval(ct,xs); B=np.polyval(cb,xs); D=np.ones_like(D)
    base=P.copy(); dk=Q[D]; dk=dk[dk<np.percentile(dk,70)+1]
    I=np.zeros(P.shape,bool)
    for q,k in enumerate(xs):
        u,v=int(round(T[q])),int(round(B[q])); I[y0+u:y0+v+1,k]=True
    lo=np.percentile(P[I],30)
    for q,k in enumerate(xs):
        u,v=int(round(T[q])),int(round(B[q])); col=Q[u:v+1,k]; f=int(min(np.percentile(Q[u:v+1,max(x,k-6):min(x+L,k+7)],20),lo+12)); base[y0+u:y0+v+1,k]=np.where((col>f-14)&(col<=f+10),col,f)
    H=int(round((B-T).mean()))+1; txt=P[I]; hi=int(np.percentile(txt,97)); hi=max(hi,int(lo)+110)
    hh=max(6,H-(2 if H>=9 else 1)); cov=kdraw.cover(t,hh,0,700 if H>=9 else 600,maxw=L-2)
    X=x+(L-cov.shape[1])//2; R=base.astype(float)
    for i in range(cov.shape[1]):
        k=X+i; cen=(np.polyval(ct,k)+np.polyval(cb,k))/2+y0; top=int(round(cen-hh/2+.5))
        for j in range(hh):
            if 0<=top+j<h and I[top+j,k]: z=min(1,cov[j,i]*1.15); R[top+j,k]+= (hi-R[top+j,k])*z
    used=np.unique(P[I]); used=used[used>0]
    M=np.abs(R[I][:,None]-used[None]).argmin(1); O=P.copy(); O[I]=used[M]; keep=I&(np.abs(R-base)<1); O[keep]=base[keep]
    LOG.append((n,hex(a),t,(int(x),int(L),H))); put(n,a,O,8)
