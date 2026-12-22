# -*- coding: utf-8 -*-
"""스테이트마다 VDP1 명령이 쓰는 그림 조각 → 디스크 파일 위치 찾기 (work/spr.pkl)"""
import sys,glob,os,struct,pickle,collections; sys.path[:0]=['tools']
import st
def cmds(V):
    p=0;n=0;seen=set();ret=None
    while n<4000 and p+32<=len(V):
        c=struct.unpack_from('>16H',V,p); n+=1
        if c[0]&0x8000: break
        if not c[0]&0x4000: yield p,c
        j=(c[0]>>12)&3
        if p in seen and j!=2: break
        seen.add(p)
        if j==0: p+=32
        elif j==1: p=c[1]*8
        elif j==2: ret=p+32; p=c[1]*8
        else: 
            if ret is None: break
            p=ret; ret=None
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    files={os.path.basename(f):open(f,'rb').read() for f in glob.glob('work/disc/*') if os.path.getsize(f)<3e6}
    O={}
    for i in range(1,42):
        S=st.load(f'work/st/{i}.state'); V=S['VDP1_VRAM']
        for p,c in cmds(V):
            t=c[0]&15
            if t>3: continue
            w=((c[5]>>8)&0x3f)*8; h=c[5]&0xff; m=(c[2]>>3)&7; a=c[4]*8
            if not w or not h: continue
            L=w*h//2 if m<2 else w*h*2 if m==5 else w*h; b=V[a:a+L]
            k=(b,w,h,m); x=O.setdefault(k,dict(st=[],where=None,cmd=c,pal=None)); x['st'].append((i,a,c))
    print('조각',len(O)); hit=collections.Counter()
    for (b,w,h,m),x in O.items():
        if len(set(b))<4: x['where']='단색'; continue
        q=max(range(0,max(1,len(b)-32),16),key=lambda o:len(set(b[o:o+32]))); r=[]
        for f,d in files.items():
            j=d.find(b[q:q+32])
            if j>=0: r.append((f,j-q,d[max(0,j-q):j-q+len(b)]==b))
        x['where']=r; hit[r[0][0] if r else '없음']+=1
    print(hit); pickle.dump(O,open('work/spr.pkl','wb'))
