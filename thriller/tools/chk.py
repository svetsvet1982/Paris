import sys,re
for p in sys.argv[1:]:
    lines=open(p).read().split('\n')
    scene=0;spk={};prev=None;last=None;n=0;prevline=None
    print(p)
    def endscene():
        pass
    scenes=[];cur=None
    for i,l in enumerate(lines,1):
        if l.startswith('## '):
            cur=set();scenes.append((l[:30],cur));prev=None;continue
        if l.startswith('@expressions'): break
        m=re.match(r'^([^:>@#][^:]*): (.*)',l)
        if m and ' || ' in l and cur is not None:
            s=m.group(1)
            if s==prev: print('  adj same speaker line',i,s)
            w=len(m.group(2).split(' || ')[0].split())
            if w>38: print('  long',i,w)
            prev=s;cur.add(s);last=(i,s)
    for t,c in scenes:
        if len(c)<2: print('  solo scene',t,c)
    # end
    tail=[l for l in lines[:lines.index('@expressions')] if l.strip()]
    print('  last:',tail[-1][:60])
