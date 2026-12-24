# -*- coding: utf-8 -*-
"""원본이 바이트까지 같은 자료 파일 짝은 한글판도 같아야 한다(build_gfx 뒤에 돌림). 다르면 원문이 덜 남은 쪽 = SCH.DAT 처럼 PAIR 로 정한 파일을 복사"""
import os,sys,hashlib,collections,shutil
sys.stdout.reconfigure(encoding='utf-8'); PAIR={'SCH2.DAT':'SCH.DAT'}
rd=lambda f:open('work/new/'+f if os.path.exists('work/new/'+f) else 'work/disc/'+f,'rb').read()
G=collections.defaultdict(list)
for f in sorted(os.listdir('work/disc')): G[hashlib.md5(open('work/disc/'+f,'rb').read()).digest()].append(f)
for b,a in PAIR.items():
    assert open('work/disc/'+a,'rb').read()==open('work/disc/'+b,'rb').read(); shutil.copyfile('work/new/'+a,'work/new/'+b)
bad=[g for g in G.values() if len({rd(f) for f in g})>1]
print('같은 원본 묶음',sum(len(g)>1 for g in G.values()),'결과가 다른 묶음',bad)
