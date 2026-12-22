# -*- coding: utf-8 -*-
"""해설(LIVE.PCM 글 섹터) → work/new_live.pkl {LBA 상대 섹터: 2048B},  뉴스(ALLWAV.BIN) → work/new_t/ALLWAV.BIN"""
import sys,re,json,pickle,collections; sys.path[:0]=['tools','work']
import tr,enc,mklive
from enc import enc as E,norm,W,lay
J=lambda n:json.load(open(f'trans/{n}.json',encoding='utf8')); REP=[]
SP={'전반','후반','연장 전반','연장 후반','추가 시간'}
def live():
    src=J('live'); K={}
    for p in('l[0-3]','lgen'): K.update(tr.load(f'trans/ko/{p}.txt'))
    D={s:K.get(i) for i,s in enumerate(src)}; o={}; c=collections.Counter()
    for x,t in mklive.live().items():
        k=D[t]
        if not k: c['없음']+=1; continue
        a=re.match(r'(\\n|\\f)*',t)[0]; b=re.search(r'(\\n|\\f)*$',t)[0]; k=norm(k.strip()); n=len([l for l in re.split(r'\\[nf]',t) if l])
        if not b and (k in SP or k.endswith((' 대',',','은,'))): k+=' '
        if W(k)<=38: r=[k]
        else:
            for m in range(2,5):
                r=lay([k],38,m)
                if r: break
            if not r or len(r)>max(n,3): REP.append((t,k,r)); r=r or [k]
        s=a+'\\n'.join(r)+b; q=E(s); assert len(q)<400; o[x]=q+b'\0'; c[len(r)]+=1
    print('해설',len(o),c,'넘침',len(REP)); return o
def news():
    src=J('news'); K=tr.load('trans/ko/n[0-4].txt'); D={s:K[i] for i,s in enumerate(src)}
    d=open('work/disc/ALLWAV.BIN','rb').read(); N=mklive.news(); o=bytearray(); reg=[]; cur=[]; bad=[]; ln=collections.Counter()
    for p,t in N:
        cur.append((p,t))
        if t.startswith('WAVE FILE'): reg.append(cur); cur=[]
    assert not cur
    for i,g in enumerate(reg):
        st=g[0][0]; assert st%2048==0,hex(st)
        ed=reg[i+1][0][0] if i+1<len(reg) else len(d); b=b''
        for p,t in g:
            m=re.match(r'#(ONNNA|OTOKO)#(\d{4})',t)
            if not m: b+=t.encode('cp932')+b'\0'; continue
            body=t[m.end():]; n=body.count('\n')+1
            ss=[s for s in re.findall(r'[^。？！]*(?:[。？！]+[」』]?|$)',body.replace('\n','')) if s]
            k=''
            for s in ss: x=norm(D[s]); k+=('' if not k or k[-1] in enc.END+'<' else ' ')+x
            r=None
            for w in(36,38,40,42,44):
                r=lay([k],w,max(n,1) if n!=2 else 2)
                if r: break
            if not r: r=lay([k],44,3) if n<3 else None
            if not r: bad.append((ss,k)); r=[k]
            ln[len(r)]+=1; b+=(m[0].encode()+E('\n'.join(r)))+b'\0'
        if len(b)>ed-st: bad.append(('구역',i,len(b),ed-st))
        o+=b.ljust(ed-st,b'\0')[:ed-st]
        print('구역',i,len(g),len(b),'/',ed-st,end=' | ')
    print('\n뉴스',ln,'문제',len(bad)); assert len(o)==len(d); return bytes(o),bad
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    L=live(); pickle.dump(L,open('work/new_live.pkl','wb')); 
    for r in REP: print(r)
    a,bad=news(); open('work/new_t/ALLWAV.BIN','wb').write(a); enc.save(); print('글자',len(enc.M))
    N={s:i for i,s in enumerate(J('news'))}
    for z in bad: print([(N[s],tr.load('trans/ko/n[0-4].txt')[N[s]]) for s in z[0]] if isinstance(z[0],list) else z)
