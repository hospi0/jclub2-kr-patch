# -*- coding: utf-8 -*-
"""글자 줄임 함수(48×48 → 12×12, 4×4 합 0~16 = 회색 단계)를 «합 ≥8 이면 흰색(15), 아니면 0»으로 — 회색 얼룩 제거. 59개 파일에 같은 함수.
  원래: tst #16,r0 / bf / mov #15,r0 / mov.b / add / mov r7,r4 / add #4,r4   바꿈: add #-8,r0 / cmp/pz r0 / subc r0,r0 / and #15,r0 / mov.b / add / sub r6,r4(=144)"""
import os,glob,sys
A=bytes.fromhex('C8108900E00F2500750164737404')+bytes.fromhex('42108BD1346C')
B=bytes.fromhex('70F84011300AC90F250075013468')+bytes.fromhex('42108BD1346C')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); n=0
    for p in sorted(glob.glob('work/disc/*')):
        if open(p,'rb').read().count(A)==0: continue
        f=os.path.basename(p); q='work/new_t/'+f; d=open(q if os.path.exists(q) else p,'rb').read(); assert d.count(A)+d.count(B)==1,f
        open(q,'wb').write(d.replace(A,B)); n+=1
    print('줄임 함수 고친 파일',n); assert n==59
