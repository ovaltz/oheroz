import sys; sys.path.insert(0,'transc')
import conv as C
n,bpm=sys.argv[1],float(sys.argv[2])
y,sr,steps,nb=C.grid(n,bpm, max_bars=12)
ev=C.notes_on_grid(n,steps); mel,mid,bas=C.voices(ev,len(steps)); ch=C.chords(y,sr,steps); dr=C.drums(y,sr,steps)
print(n,'bars',nb)
for b in range(min(nb,8)):
    r=range(b*16,b*16+16)
    print('bar',b,'ch',[C.NN[x[0]]+x[1] for x in ch[b*2:b*2+2]])
    print('  mel',' '.join(C.NN[mel[i][0]%12]+str(mel[i][0]//12-1) if mel[i] else '.' for i in r))
    print('  mid',' '.join(C.NN[mid[i][0]%12] if mid[i] else '.' for i in r))
    print('  bas',' '.join(C.NN[bas[i][0]%12] if bas[i] else '.' for i in r))
    print('  K  ',''.join('x' if dr['kick'][i] else '.' for i in r),' S ',''.join('x' if dr['snare'][i] else '.' for i in r),' H ',''.join('x' if dr['hat'][i] else '.' for i in r))
