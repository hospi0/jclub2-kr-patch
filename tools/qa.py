# -*- coding: utf-8 -*-
"""번역 전수 검사: 번호 누락·토큰·남은 일본어·글꼴 밖 글자"""
import json,re,glob,sys,collections
def load(p):
    o={}
    for f in glob.glob(p):
        for l in open(f,encoding='utf8'):
            m=re.match(r'(\d+) (.*)',l.rstrip('\n'))
            if m:
                i=int(m[1])
                if i in o and o[i]!=m[2]: print('겹침',f,i)
                o[i]=m[2]
    return o
JP=re.compile('[ぁ-んァ-ヶｦ-ﾝ一-龥ー]')
TOK=re.compile(r'%-?\d*[a-zA-Z$]|#[A-Za-z0-9_]+#|>[A-Z]|<|\^')
def chk(name,src,ko,order=True):
    miss=[i for i in range(len(src)) if i not in ko]
    print(name,len(src),'누락',len(miss),miss[:60])
    for i,t in sorted(ko.items()):
        s=src[i]; s=(s if isinstance(s,str) else s[2]).replace('\x0b','^').replace('\\f','')
        if JP.search(t): print('  일본어',i,t)
        a,b=TOK.findall(s),TOK.findall(t)
        if (a!=b if order else sorted(a)!=sorted(b)): print('  토큰',i,a,b,'|',s[:60],'|',t[:60])
if __name__=='__main__':
    J=lambda n:json.load(open(f'trans/{n}.json',encoding='utf8'))
    chk('뉴스',J('news'),load('trans/ko/n[0-9].txt'),False)
    chk('해설',J('live'),load('trans/ko/l[0-9g][!b]*.txt')|load('trans/ko/l[0-9].txt'),False)
    U=J('units'); U=[x if isinstance(x,str) else x for x in U]
    chk('긴 글',[x if isinstance(x,str) else x[-1] for x in U],load('trans/ko/u*.txt'),False)
    chk('짧은 글',[x[2] for x in J('src')][:1785],load('trans/ko/s?.txt'),False)
