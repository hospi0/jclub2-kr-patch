# -*- coding: utf-8 -*-
"""명단 레코드에서 «성 이름» 전부 찾기: (파일, 위치, 바이트수, 글, 칸크기)"""
import re,glob,os
K=rb'(?:[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|\x81[\x58\x45]|\x82[\x9f-\xf1]|\x83[\x40-\x7e\x80-\x96\x9f-\xd6]|\x84[\x40-\x7e\x80-\x91])'
P=re.compile(rb'('+K+rb'{1,4}) ('+K+rb'{1,4})(?=\x00)')
def scan():
    out=[]
    for p in sorted(glob.glob('work/disc/*')):
        f=os.path.basename(p)
        if os.path.getsize(p)>3_000_000 or f in('LIVE.PCM',): continue
        d=open(p,'rb').read()
        for m in P.finditer(d):
            try: s=m.group().decode('cp932')
            except: continue
            out.append((f,m.start(),len(m.group()),s,d[max(0,m.start()-2):m.end()+12]))
    return out
if __name__=='__main__':
    import collections
    o=scan(); c=collections.Counter(x[0] for x in o); print(c.most_common(40))
    N=collections.Counter(x[3] for x in o if c[x[0]]>20); print(len(N))
    S=dict.fromkeys(n.split(' ')[0] for n in N); G=dict.fromkeys(n.split(' ')[1] for n in N); print(len(S),len(G))
    open('work/names.txt','w',encoding='utf-8').write('\n'.join(N))
    print(' '.join(S)); print('-----'); print(' '.join(G))
