# uso: python marca.py NOME:hash ...  — marca d'água leve: só "PRÉVIA" em 3 pontos na diagonal
import sys
from PIL import Image,ImageDraw,ImageFont
U='/root/.claude/uploads/2257bdf4-1523-5b9a-994b-213b0d64e6c2/'
FT='src/templates/52-cliente-la-celeste/fonts/Poppins-Medium.ttf'
for a in sys.argv[1:]:
    n,h=a.split(':')
    im=Image.open(U+h+'-image.jpg').convert('RGB');w,hh=im.size;s=min(w,hh)
    L=Image.new('RGBA',(w,hh),(0,0,0,0));f=ImageFont.truetype(FT,int(s*.09))
    for fx,fy in((.28,.22),(.5,.5),(.72,.78)):
        t=Image.new('RGBA',(int(s*.6),int(s*.2)),(0,0,0,0));d=ImageDraw.Draw(t)
        d.text((t.width/2,t.height/2),'PRÉVIA',font=f,anchor='mm',fill=(255,255,255,70),stroke_width=max(1,int(s*.002)),stroke_fill=(0,0,0,35))
        t=t.rotate(25,resample=Image.BICUBIC,expand=True);L.alpha_composite(t,(int(w*fx-t.width/2),int(hh*fy-t.height/2)))
    Image.alpha_composite(im.convert('RGBA'),L).convert('RGB').save(f'planejados-fotos-PREVIA/{n}.jpg',quality=88)
