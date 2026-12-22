import sys,pickle;sys.path[:0]=['work']
import real,collections
R=pickle.load(open('work/ext.pkl','rb')); miss=collections.Counter(); ex=collections.defaultdict(list)
for f,a,n,s in real.C:
    g=R.get(f,(0,{}))[1]; b=s.encode('cp932')
    if a in g or any((a+k) in g for k in range(1,min(n,8))) or any((a-k) in g and len(g[a-k][0])>k for k in range(1,600)): continue
    miss[f]+=1; ex[f].append((a,s))
print(sum(miss.values()))
for f,n in miss.most_common(60): 
    e=ex[f]; print(f,n,[(hex(a),s[:30]) for a,s in e[::max(1,len(e)//5)][:5]])
