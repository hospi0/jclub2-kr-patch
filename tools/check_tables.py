# -*- coding: utf-8 -*-
"""빌드 뒤 검사(work/new): ① 간격 표 머리 포인터 그대로·줄마다 번역 ② 빠졌던 문장 ③ 옮긴 글 뒤 주인 없는 표 0 ④ 원본 포인터 전수에 남은 원문 ⑤ 표 밖 자료 안 바뀜"""
import sys,pickle,struct,os,re,bisect,collections,json; sys.path[:0]=['tools','work']; sys.stdout.reconfigure(encoding='utf-8')
import enc,tables
R=pickle.load(open('work/ext.pkl','rb')); rd=lambda p:open(p,'rb').read(); bad=0
for f,L in tables.T.items():
    o=rd('work/disc/'+f); n=rd('work/new/'+f); b=R[f][0]
    for h,st,of,cap,nm,_ in L:
        ps=[i for i in range(0,len(o)-3,4) if h<=struct.unpack_from('>I',o,i)[0]-b<h+st*len(nm)]
        mv=[hex(i) for i in ps if o[i:i+4]!=n[i:i+4]]; g=[enc.dec(n[h+i*st+of:h+i*st+of+cap+1].split(b'\0')[0]) for i in range(len(nm))]
        keep=all(o[h+i*st+j]==n[h+i*st+j] for i in range(len(nm)) for j in range(st) if not of<=j<of+cap and i*st+j<st*len(nm))
        ok=not mv and g==[enc.norm(x) for x in nm] and keep; bad+=not ok; print('✅' if ok else '✗',f,hex(h),'줄',len(nm),'표를 가리키는 곳',len(ps),'옮김',mv,'칸 밖 그대로',keep,g[:3])
for f,l in tables.EXTRA.items():
    o=rd('work/disc/'+f); n=rd('work/new/'+f); b=R[f][0]
    for a in l:
        for i in range(0,len(o)-3,4):
            if o[i:i+4]==struct.pack('>I',a+b):
                q=struct.unpack_from('>I',n,i)[0]-b; print('  ',f,hex(a),repr(enc.dec(n[q:q+120].split(b'\0')[0])))
