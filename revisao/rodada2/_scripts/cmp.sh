# cmp.sh nome modulo area cams : antes em cima, depois embaixo
R=$(cd ..; pwd -W)
SC=2 python prev.py antes "$R/_a.png" $2 $3 $4 2>&1 | grep -v ^cut
SC=2 python prev.py ../../../oheroz-snes/tools "$R/_d.png" $2 $3 $4 2>&1 | grep -v ^cut
python -c "
from PIL import Image; a=Image.open(r'$R/_a.png'); d=Image.open(r'$R/_d.png')
o=Image.new('RGB',(a.width,a.height+d.height+6),(200,0,0)); o.paste(a,(0,0)); o.paste(d,(0,a.height+6)); o.save(r'$R/$1_antes_depois.png')"
