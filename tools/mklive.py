# 해설(LIVE.PCM)·뉴스(ALLWAV.BIN) 글을 문장 덩어리로 나눠 trans/live_units.json, trans/news_units.json 에 적는다
import struct,re,json,sys,os
b=open('work/disc/GAME.BIN','rb').read()
TAB=struct.unpack_from('>8178I',b,0x6393c)
def live():
    f=open('work/LIVE.PCM','rb'); o={}
    for x in TAB:
        f.seek(x*2048); s=f.read(2048); k=s.find(b'\0')
        if k>0: o[x]=s[:k].decode('cp932')
    return o
def news():
    d=open('work/disc/ALLWAV.BIN','rb').read(); r=[];p=0
    while p<len(d):
        if d[p]==0: p+=1; continue
        e=d.find(b'\0',p); e=len(d) if e<0 else e
        r.append((p,d[p:e].decode('cp932'))); p=e+1
    return r
if __name__=='__main__':
    L=live(); u=list(dict.fromkeys(L.values()))
    json.dump(u,open('trans/live.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    N=news(); nu=[]
    for p,t in N:
        m=re.match(r'#(ONNNA|OTOKO)#(\d{4})',t)
        if not m: continue
        body=t[m.end():]
        for s in re.findall(r'[^。？！]*(?:[。？！]+[」』]?|$)',body.replace('\n','')):
            if s: nu.append(s)
    nu=list(dict.fromkeys(nu))
    json.dump(nu,open('trans/news.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    print(len(u),sum(map(len,u)),len(nu),sum(map(len,nu)))
