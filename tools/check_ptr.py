# -*- coding: utf-8 -*-
"""그림 넣기가 그림 뒤의 주소표를 덮었는지 전수 검사: 자기 파일 안을 가리키는 4바이트가 두 개 이상 모인 자리가 그림 조각 단계에서 바뀌면 실패"""
import sys,os,glob,struct,pickle,collections; sys.path[:0]=['tools']
import numpy as np
X=pickle.load(open('work/ext.pkl','rb'))
def main(nd='work/new/'):
    R=pickle.load(open('work/rec.pkl','rb')); G=collections.defaultdict(list); bad=0
    for r in R: G[r[0]].append((r[1],r[1]+len(r[5]),r[7],r[2],r[3]))
    for i in range(10):
        for k,v in pickle.load(open(f'work/copies{i}.pkl','rb')).items(): G[k]+=[(a,a+l,'사본',0,0) for a,l in v]
    for p in sorted(glob.glob('work/disc/*')):
        f=os.path.basename(p); q=nd+f
        if not os.path.exists(q) or f not in G: continue
        o,n=open(p,'rb').read(),open(q,'rb').read()
        B=X[f][0] if f in X else 0x06028000 if f in('SGAME.BIN','LOGO.BIN','OPTION.BIN') else None
        if B is None: continue
        P=[i for i in range(0,len(o)-3,4) if B<=struct.unpack_from('>I',o,i)[0]<B+len(o)]; S=set(P)      # 자기 파일 안을 가리키는 값
        isp=lambda i: i in S and any(k in S for k in(i-12,i-8,i-4,i+4,i+8,i+12))                          # 가까이 하나 더 있는 것만
        for a,e,g,w,h in sorted(set(G[f])):
            H=[]
            for i in range(a+3&~3,min(e,len(o)-3),4):
                if o[i:i+4]!=n[i:i+4]:
                    if isp(i): H.append((hex(i),o[i:i+4].hex(),n[i:i+4].hex()))
            if H: bad+=1; print('⛔',f,hex(a),w,h,g,len(H),H[:4])
    print('주소가 덮인 조각',bad); return bad
if __name__=='__main__': sys.stdout.reconfigure(encoding='utf-8'); sys.exit(1 if main() else 0)
