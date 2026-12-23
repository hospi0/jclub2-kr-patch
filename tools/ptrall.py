import pickle,struct,os,re,collections,json
R=pickle.load(open('work/ext.pkl','rb')); T=json.dumps(json.load(open('trans/src.json',encoding='utf-8')),ensure_ascii=False); bg={T[i:i+2] for i in range(len(T)-1)}
OK=re.compile(r'[ -~\nぁ-んァ-ヶｦ-ﾟ一-龥ー、。！？「」『』・％：（）／　…～×→←↑↓○●△▲□■◇◆☆★Ａ-Ｚａ-ｚ０-９\x0b々〇－]+')
C=collections.OrderedDict()
for f,(b,g) in R.items():
    if re.match(r'(MTN|CL\d|JFACE|ST\d|UN_|LV_|IV_|SAK|YAK)',f): continue
    o=open('work/disc/'+f,'rb').read(); p='work/new/'+f; p=p if os.path.exists(p) else 'work/new_t/'+f; n=open(p,'rb').read() if os.path.exists(p) else o
    for i in range(0,len(o)-3,4):
        v=struct.unpack_from('>I',o,i)[0]-b
        if not 0<v<len(o): continue
        e=o.find(b'\0',v,v+300)
        if e-v<2: continue
        try: s=o[v:e].decode('cp932')
        except: continue
        j=re.findall('[ぁ-んァ-ヶｦ-ﾟ一-龥]',s)
        if len(j)<2 or not OK.fullmatch(s): continue
        w=struct.unpack_from('>I',n,i)[0]-b
        if n[w:w+e-v]!=o[v:e]: continue
        k=[s[q:q+2] for q in range(len(s)-1)]
        if sum(x in bg for x in k)<.7*len(k): continue
        C.setdefault(s,[]).append((f,hex(i),hex(v),v in g))
for s,L in C.items(): print(repr(s)[:110],len(L),L[:4])
