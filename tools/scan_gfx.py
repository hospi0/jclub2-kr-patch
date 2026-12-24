import sys,os,collections,importlib,pickle; sys.path[:0]=['tools','work']
import gfxlib
if __name__=='__main__':
    for i in range(1,10): importlib.import_module(f'gfxspec{i}').run()
    print(len(gfxlib.REC)); pickle.dump(gfxlib.REC,open('work/rec.pkl','wb'))
    s=collections.OrderedDict()
    for r in gfxlib.REC: s.setdefault(r[0],0); s[r[0]]+=1
    for k in s:
        if '@' in k:
            f,p=k.split('@'); v=next(x for x in gfxlib.Z[f] if x[0]==int(p,16)); print(k,s[k],'압축',v[1]-v[0],'푼',len(v[2]),v[3])
