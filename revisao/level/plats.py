import numpy as np, mapas as M
def stood(c, djok):
    start=[(48,(176-48)<<4,0,1,0)]
    seen=set(start); fr=list(start); cells=set()
    while fr:
        nf=[]
        for st in fr:
            px,py,vy,g,dj=st
            if g:
                fy=(py>>4)+48
                for xx in (px+9,px+22):
                    if M.flags(c,xx,fy)&3: cells.add((fy>>4,xx>>4))
            acts=[0]+([1] if g else ([2] if djok and not dj else []))
            for d in (-1,0,1):
                for a in acts:
                    s=M.step(c,px,py,vy,g,dj,d,a,True,djok)
                    # reduz estado: no chao so importa px
                    if s[3]: s=(s[0],s[1],0,1,0)
                    if s not in seen: seen.add(s); nf.append(s)
        fr=nf
    return cells
for a,(s,n) in M.AREAS.items():
    c=M.coll_of(s)
    pl={(r,x) for r in range(11) for x in range(128) if c[r,x]==2}
    if not pl: continue
    s1=stood(c,False)
    miss=sorted(pl-s1)
    rows=sorted({r for r,x in pl})
    print(a,n,'plataformas linhas',[r*16 for r in rows],'inalcancaveis c/ pulo simples:',[(x*16,r*16) for r,x in miss][:12])
