# -*- coding: utf-8 -*-
"""오버레이 글 넣기 → work/new/*. 제자리 우선, 넘치면 같은 파일의 빈 자리로 옮기고 포인터 고침"""
import sys,pickle,collections,struct,re,os; sys.path[:0]=['tools','work']
import tr,enc,real,names,tables
from enc import enc as E,norm,W,lay,END
R=pickle.load(open('work/ext.pkl','rb')); REP=[]
def rd(f): return open('work/disc/'+f,'rb').read()
tr.EX.update({k:v for k,v in tables.EXT.items() if k not in tr.EX and not tr.ko2(k,'')}); tr.EX.update({k:v for k,v in tables.NICK.items() if k not in tr.EX}); tr.EX.update({'野々村 芳和':'노노무라','佐々木 丈文':'사사키'})
for _f,_l in tables.EXTRA.items():      # 추출이 건너뛴 묶음 첫 문장
    _d=rd(_f); _b,_g=R[_f]
    for _a in _l:
        _x=_d[_a:_d.index(b'\0',_a)]; assert _x.decode('cp932') in tables.EXT and _a not in _g,(_f,hex(_a),_x)
        _p=[i for i in range(0,len(_d)-3,4) if _d[i:i+4]==struct.pack('>I',_a+_b)]; assert _p; _g[_a]=(_x,_p)
def layout(s,us,wf):
    """긴 글: s 원문, us 덩어리 번역 목록, wf 파일 최대 폭"""
    ls=s.split('\n'); m=max(W(l) for l in ls); n=len(ls)
    lead=''; 
    while us and us[0].startswith('\n') : break
    t=norm(us[0]) if us else ''
    for u in us[1:]:
        u=norm(u); t+=('' if t[-1:] in END else '\n')+u
    if s.endswith('\n') and not t.endswith('\n'): t+='\n'      # 뒤에 다른 글이 이어 붙는 조각
    head=re.match(r'\n*',t)[0]; tail=re.search(r'\n*$',t)[0]; core=t.strip('\n')
    P=core.split('\n'); n0=max(1,n-len(head)-len(tail))
    if any('  ' in p or p.startswith(' ') for p in P): return t,W   # 손으로 맞춘 표
    if max(W(p) for p in P)<=m and len(P)>=n0 and len(P)<=n0: return t,'그대로'
    for w in range(max(16,m),max(m,wf)+1,2):
        r=lay(P,w,n0)
        if r: return head+'\n'.join(r)+tail,'ok'
    if n0<3 and n0>1:
        r=lay(P,max(m,wf),3)
        if r: return head+'\n'.join(r)+tail,'줄늘림'
    r=lay(P,48,max(n0,3)); REP.append(('폭',s,core)); return head+'\n'.join(r or P)+tail,'넘침'
def text(s,f,wf):
    k=tr.ko2(s,f)
    if not k: return None
    t,kind=k
    if kind=='long':
        t,_=layout(s,list(t),wf); ST[_]+=1
    else:
        t=norm(t) if kind!='auto' else t
        if len(s)>12 and '\n' not in t and '\n' in s: t,_=layout(s,[t],wf)
    if '%%' in t and '%%' not in s and '%' not in s.replace('％',''): t=t.replace('%%','%')
    return t
ST=collections.Counter()
FIXW={}
def filew(f):
    g=R[f][1]; w=[max(W(l) for l in x.decode('cp932').split('\n')) for x,_ in g.values() if b'\n' in x]
    w=[x for x in w if x<=44]; return max(w+[34])
KN=re.compile(r'[ぁ-んァ-ヶーｦ-ﾟ・･ .Ａ-Ｚ一-龥Α-Ωа-яЁ-Я々]+')
def name(s,mx):
    """명단 이름 → 한글(바이트 ≤mx)"""
    t=s.strip(' ・･')
    if len(t)<2: return ONE.get(t) or tr.SURN.get(t)
    if t in tr.EX: return tr.EX[t]
    if ' ' in t and t.count(' ')==1:
        a,b=t.split(' ')
        if a in tr.SURN:
            r=tr.SURN[a]+(' '+tr.GIVN[b] if b in tr.GIVN else '')
            return r if len(E(r))<=mx else tr.SURN[a]
    k=tr.ko(t)
    if k and k[1]!='long' and len(E(norm(k[0])))<=mx: return norm(k[0])
    if t in tr.SURN: return tr.SURN[t]
    if tr.KANA.fullmatch(t):
        r=tr.foreign(t).replace('·','・')
        for sep in(' ','・','·'):
            if len(E(r))>mx and sep in r: r=r.split(sep)[-1]
        return r
    return None
def field(d,a,lim=15):
    e=d.find(b'\0',a,a+lim)
    if e<=a: return None
    try: s=d[a:e].decode('cp932')
    except: return None
    return s if KN.fullmatch(s) and len(s)>1 else None
ONE={'狼':'늑대'}
def one(d,a):
    """한 글자 성(窪·林·堀…) — field() 는 두 글자부터라 따로"""
    if d[a+2]: return None
    try: s=d[a:a+2].decode('cp932')
    except UnicodeDecodeError: return None
    return s if s in ONE or s in tr.SURN else None
def rosters(f,d):
    """이름 레코드 {위치:(원문,용량)}"""
    o={}
    if f=='BPINFO.DAT':
        for i in range(len(d)//68):
            s=field(d,i*68+1,13)
            if s: o[i*68+1]=(s,12)
        return o
    if f=='LV_NAME.BIN':
        i=0x13b14-(0x13b14//20)*20
        for a in range(i,len(d)-20,20):
            s=field(d,a+4,17) or one(d,a+4)
            if s: o[a+4]=(s,15)
        return o
    A=[(a,s) for ff,a,n,s,_ in NS if ff==f]
    if len(A)<100: return o
    todo=[(a,s) for a,s in A]; pos={a for a,_ in A}
    for i in range(len(A)-1):
        dl=A[i+1][0]-A[i][0]
    for st in(48,36):
        for a,s in A:
            if not (a+st in pos or a-st in pos): continue
            for sg in(-st,st):
                b=a+sg
                while b>0 and b not in pos and b not in o:
                    x=field(d,b,14)
                    if not x or d[b-1]>0x7f and False: break
                    o[b]=(x,13); b+=sg
    for a,s in A: o[a]=(s,13)
    return o
NS=names.scan()
def cap(d,a,n,mx=40):
    e=a+n
    while e<len(d) and d[e]==0 and e-a<mx: e+=1
    return e-a-1
TOWN10={'会津若松市':'아이즈시','大阪狭山市':'사야마시','河内長野市':'나가노시','大和郡山市':'코리야마시','大和高田市':'타카다시','武蔵村山市':'무라야마시','各務原市':'카카미시','上福岡市':'후쿠오카시','沖永良部島':'에라부섬','徳之島町':'토쿠노시마','四Ε畷市':'시조나와테','五所川原市':'고쇼가와라','陸前高田市':'리쿠젠시','豊後高田市':'분고타카다','常陸太田市':'히타치오타','西之表市':'니시노오모','都城市':'미야코노조','浦和市':'우라와시','足柄上郡':'아시가라군','足柄下郡':'아시가라군','尾張旭市':'아사히시','境港市':'사카이시'}
DIR=(('키타','北','북'),('히가시','東','동'),('니시','西','서'),('미나미','南','남'),('카미','上','상'),('시모','下','하'),('나카','中','중'))
def town10(s):
    if s in TOWN10: return TOWN10[s]
    r=tr.town(s)
    if not r: return None
    if len(r)<=5: return r
    if s[-1] in tr.SUFT and len(r)-len(tr.SUFT[s[-1]])<=5 and not any(s.startswith(j) and len(r)>6 for _,j,_ in DIR): return r[:-len(tr.SUFT[s[-1]])]
    for k,j,v in DIR:
        if s.startswith(j) and r.startswith(k):
            q=v+r[len(k):]
            if len(q)<=5: return q
            q=q[:-len(tr.SUFT[s[-1]])]
            if len(q)<=5: return q
    return r[:-1] if len(r)==6 else None
def build(f,pack=False):
    d=rd(f); o=bytearray(d); n=collections.Counter(); prot=tables.apply(f,d,o,E); TB=list(prot)
    ros=rosters(f,d)
    for a,(s,c) in ros.items():
        if any(x<=a<y for x,y in TB): continue
        L=len(s.encode('cp932')); c=min(c,cap(d,a,L,c+1)); t=name(s,c)
        if t is None: REP.append(('이름없음',f,hex(a),s)); prot.append((a,a+L)); continue
        b=E(t)
        if len(b)>c: REP.append(('이름넘침',f,s,t,c)); b=b''; continue
        o[a:a+max(L,len(b))]=b.ljust(max(L,len(b)),b'\0'); prot.append((a,a+c+1)); n['이름']+=1
    if f=='TOWNSEL.BIN':
        for a in range(0x3bc2c,0x49018,44):
            s=d[a:a+11].split(b'\0')[0].decode('cp932'); prot.append((a,a+11)); t=town10(s)
            if not t: REP.append(('지명',s)); continue
            b=E(t); assert len(b)<=10,(s,t); o[a:a+10]=b.ljust(10,b'\0'); n['지명']+=1
    if f=='NAME.BIN': prot.append((0x746c,0xd3e0))
    import bisect
    prot.sort(); PA=[x for x,_ in prot]
    def inp(a,L=1):
        i=bisect.bisect_right(PA,a+L-1)-1
        return i>=0 and prot[i][1]>a
    if f in R:
        base,g=R[f]; wf=filew(f); S={}
        allb={a:len(x) for a,(x,_) in g.items()}
        for a,(x,p) in g.items():
            if inp(a): continue
            s=x.decode('cp932'); t=tables.REGION.get((f,a)) or text(s,f,wf)
            if t is not None and t!=s: S[a]=(x,E(t),[q for q in p])
        un=[(a,a+L) for a,L in allb.items() if a not in S]
        msites=sorted(a for ff,a,L,s in real.C if ff==f and a not in allb and not inp(a,L) and not any(q<a<=q+allb[q] for q in allb))
        # 추가 참조(앞이 0 아니라 빠진 것)
        for ff,a,L,s in real.C:
            if ff==f and a in msites and a%4==0:
                q=struct.pack('>I',a+base); p=[i for i in range(0,len(d)-3,4) if d[i:i+4]==q]
                t=text(s,f,wf)
                if p and t is not None and t!=s: S[a]=(s.encode('cp932'),E(t),p); msites.remove(a)
        free=[]; big=[]
        starts=sorted(S); 
        for i,a in enumerate(starts):
            x,b,p=S[a]; e=a+len(x)+1
            sub=[q for q in allb if a<q<a+len(x)]                      # 안쪽을 가리키는 다른 문자열
            sup=[q for q in allb if q<a<q+allb[q]]
            while e%4 and e<len(d) and d[e] in(0,0xff) and e not in allb: e+=1
            fixed=any(a+len(x)<m<=a+len(x)+64 for m in msites) and (f,a) not in tables.MOVABLE
            room=e-a
            if sub: room=min(sub)-a if len(b)+1>min(sub)-a else room
            if not(pack and not fixed) and len(b)+1<=e-a and not sub and not sup:
                o[a:e]=b+b'\0'*(1)+bytes(d[a+len(b)+1:e]) if 0 else (b+b'\0').ljust(e-a,b'\0' if d[e-1]==0 else b'\xff'); n['제자리']+=1
                f2=(a+len(b)+1+3)&~3
                if f2<e and not fixed: free.append([f2,e])
            else:
                big.append((a,x,b,p,fixed,e,sub or sup))
                if not fixed and not sup and not any(a<y and z<e for z,y in un): free.append([a,e])
        # 합치기
        free.sort(); F=[]
        for a,e in free:
            if F and a<=F[-1][1]: F[-1][1]=max(e,F[-1][1])
            else: F.append([a,e])
        F=[[a if pack else (a+3)&~3,e] for a,e in F]; F=[z for z in F if z[1]-z[0]>=(3 if pack else 8)]
        done={}; 
        for a,x,b,p,fixed,e,ov in sorted(big,key=lambda z:-len(z[2])):
            if fixed: 
                REP.append(('고정넘침',f,hex(a),x.decode('cp932'),enc.dec(b),len(x),len(b))); n['고정넘침']+=1; continue
            sf=next((q0+len(k)-len(b) for k,q0 in done.items() if k.endswith(b)),None) if pack and len(b)<8 else None
            if b in done: q=done[b]
            elif sf is not None: q=sf
            else:
                c=[z for z in F if z[1]-z[0]>=len(b)+1]
                if not c:
                    if not pack: return build(f,True)
                    REP.append(('자리없음',f,hex(a),x.decode('cp932'),enc.dec(b),len(x),len(b))); n['자리없음']+=1; continue
                z=min(c,key=lambda z:z[1]-z[0]); q=z[0]; o[q:q+len(b)+1]=b+b'\0'; z[0]=q+len(b)+1 if pack else (q+len(b)+1+3)&~3; done[b]=q
            for i in p:
                if (f,i) in((('TITLE.BIN',0x47aac)),): continue   # 압축 그림 안에서 우연히 같은 값
                assert o[i:i+4]==struct.pack('>I',a+base),(f,hex(i)); o[i:i+4]=struct.pack('>I',q+base)
            n['옮김']+=1
        MS=set(msites)
        # 포인터 없는 자리
        for ff,a,L,s in real.C:
            if ff!=f or a not in MS: continue
            t=text(s,f,wf)
            if t is None or t==s: continue
            b=E(t); c=cap(d,a,L) if L<24 else L
            if len(b)>c: REP.append(('칸넘침',f,hex(a),s,t,c,len(b))); n['칸넘침']+=1; continue
            o[a:a+max(L,len(b))]=b.ljust(max(L,len(b)),b'\0'); n['칸']+=1
    if pack: n['꽉채움']=1
    if f in R:      # 끝 대조: 가리키는 글이 다른 글에 덮이지 않았나
        for a,(x,b,p) in S.items():
            for i in p:
                if (f,i)==('TITLE.BIN',0x47aac): continue
                q=struct.unpack_from('>I',o,i)[0]-base
                if o[q:q+len(b)+1]!=b+b'\0': REP.append(('덮임',f,hex(a),x.decode('cp932'),enc.dec(b),hex(q),bytes(o[q:q+len(b)]).hex())); n['덮임']+=1
    assert len(o)==len(d); return bytes(o),n
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); os.makedirs('work/new_t',exist_ok=True)
    fs=sorted(set(R)|{a for a,*_ in real.C}-{'ALLWAV.BIN','LIVE.PCM'}); tot=collections.Counter()
    for f in fs:
        if f in('0',) or re.match(r'(CL\d|CLH_|IV_|JFACE|JFUNI|MTN|ETC_MDL|ST\d|ST_|UN_|T_NAME|SCNTBL|LV_DT|LOGOMV|ORI|CHOU|CA_)',f): continue
        b,n=build(f); tot+=n
        if f=='NAME.BIN': import build_name; b=build_name.patch(b)
        if b!=rd(f): open('work/new_t/'+f,'wb').write(b); print(f,dict(n),end=' | ')
    enc.save(); print('\n합',tot,ST,'글자',len(enc.M),'/',len(enc.SL))
    c=collections.Counter(r[0] for r in REP); print(c)
    with open('work/rep.txt','w',encoding='utf8') as h:
        for r in dict.fromkeys(tuple(map(repr,r)) for r in REP): h.write('\t'.join(r)+'\n')
