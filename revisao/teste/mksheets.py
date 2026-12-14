import sys,glob
from bot import sheet
tag=sys.argv[1]; per=int(sys.argv[2]) if len(sys.argv)>2 else 20
p=sorted(glob.glob('shots/%s/%s_0*.png'%(tag,tag)))
for i in range(0,len(p),per): print(sheet(p[i:i+per],'shots/_sheet_%s_%d.png'%(tag,i//per),cols=5,w=192,h=168))
