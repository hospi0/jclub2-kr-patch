# -*- coding: utf-8 -*-
"""색표 덮음 검사: 바꾼 그림 조각(work/rec.pkl)의 원본 바이트 안에 «색표꼴 16색»이 있는데 새 바이트가 다르면 알린다"""
import struct,sys,pickle
sys.stdout.reconfigure(encoding='utf-8'); bad=0
for n,a,w,h,bpp,o,b,g in pickle.load(open('work/rec.pkl','rb')):
    if bpp!=4: continue
    L=len(o)//2; v=struct.unpack('>%dH'%L,o[:L*2]); x=struct.unpack('>%dH'%L,b[:L*2]); i=0
    while i+16<=L:
        q=v[i:i+16]
        z=[(c&31,c>>5&31,c>>10&31) for c in q]; d=sum(sum(abs(p-r) for p,r in zip(s,t)) for s,t in zip(z[1:],z[2:]))/14
        if all(c<0x8000 for c in q) and len(set(q))>=11 and d<13:
            if v[i:i+16]!=x[i:i+16]: bad+=1; print(n,hex(a+i*2),g,'%dx%d'%(w,h),'조각 시작+%x'%(i*2),' '.join('%04x'%c for c in q))
            i+=16
        else: i+=1
print('색표를 덮은 조각',bad)
