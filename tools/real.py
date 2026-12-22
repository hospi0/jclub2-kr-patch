import ast,collections,re
A=[]
for l in open('work/scan.tsv',encoding='utf-8'):
    f,a,n,s=l.rstrip('\n').split('\t',3); A.append((f,int(a,16),int(n),ast.literal_eval(s)))
def sc(s):
    t=[c for c in s if c>' ']; 
    if not t: return 0
    g=sum(1 for c in t if '\u3041'<=c<='\u3093' or '\u30a1'<=c<='\u30fc' or c in '、。！？「」・％' or '０'<=c<='ｚ')
    k=sum(1 for c in t if '\u4e00'<=c<='\u9fff' and c.encode('cp932')[0]<0x98); hw=sum('\uff61'<=c<='\uff9f' for c in t); a=sum(c<'\x7f' for c in t)
    r=sum(1 for c in t if '\u4e00'<=c<='\u9fff' and c.encode('cp932')[0]>=0x98)
    if r*5>len(t): return 0
    if hw and hw<len(t)*.3 and hw>3: return 0
    return (g+k*.8+a*.5+hw*.4)/len(t)
B=[x for x in A if sc(x[3])>=.6 and not re.search('[\x01-\x08\x0b-\x1a]{2}',x[3])]
# 이웃 밀집
C=[]
for i,x in enumerate(B):
    ok=any(0<=j<len(B) and B[j][0]==x[0] and abs(B[j][1]-x[1])<240 for j in(i-1,i+1))
    h=sum('\u3041'<=c<='\u3093' for c in x[3])
    if ok or h>=6: C.append(x)
if __name__=='__main__':
    c=collections.OrderedDict()
    seen=set()
    for x in C:
        v=c.setdefault(x[0],[0,0,0]); v[0]+=1;v[1]+=len(x[3])
        if x[3] not in seen: seen.add(x[3]); v[2]+=len(x[3])
    print('합계',len(C),'고유',len(seen),'글자',sum(map(len,seen)),'| 16자 이상',sum(len(s)>=16 for s in seen),sum(len(s) for s in seen if len(s)>=16))
    for f,v in sorted(c.items(),key=lambda x:-x[1][2])[:80]: print(f,*v,end=' | ')
    print(); 
    for f in('ALLWAV.BIN','DRAFT_J.BIN','DRAFT_N.BIN','PREGAME.BIN','MEETING.BIN','PRACTICE.BIN','EVENT.BIN','DROOM04.BIN','JFACE00.BIN','LV_NAME.BIN','PL_CHECK.BIN','SPONSOR.DAT'):
        z=[x for x in C if x[0]==f]; print('##',f); 
        for x in z[len(z)//6::max(1,len(z)//5)]: print(hex(x[1]),repr(x[3])[:150])
