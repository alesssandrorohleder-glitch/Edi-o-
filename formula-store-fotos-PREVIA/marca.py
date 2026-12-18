# uso: python marca.py NOME:hash ...  (marca d'água sutil nas fotos enviadas)
import sys
from PIL import Image,ImageDraw,ImageFont
U='/root/.claude/uploads/2257bdf4-1523-5b9a-994b-213b0d64e6c2/'
FT='src/templates/52-cliente-la-celeste/fonts/Poppins-Medium.ttf'
for a in sys.argv[1:]:
    n,h=a.split(':')
    im=Image.open(U+h+'-image.jpg').convert('RGB');w,hh=im.size;s=min(w,hh)
    L=Image.new('RGBA',(w*2,hh*2),(0,0,0,0));d=ImageDraw.Draw(L);f=ImageFont.truetype(FT,int(s*.032))
    txt='PRÉVIA  ·  @alecreator_motion';tw=d.textlength(txt,font=f);sx=int(tw*1.6);sy=int(s*.28)
    for r,y in enumerate(range(0,hh*2,sy)):
        for x in range(-(r%2)*sx//2,w*2,sx): d.text((x,y),txt,font=f,fill=(255,255,255,46),stroke_width=max(1,int(s*.0015)),stroke_fill=(0,0,0,26))
    L=L.rotate(30,resample=Image.BICUBIC).crop((w//2,hh//2,w//2+w,hh//2+hh))
    d=ImageDraw.Draw(L);f2=ImageFont.truetype(FT,int(s*.03));t2='@alecreator_motion';t2w=d.textlength(t2,font=f2)
    d.text((w-t2w-s*.04,hh-s*.075),t2,font=f2,fill=(255,255,255,150),stroke_width=2,stroke_fill=(0,0,0,90))
    Image.alpha_composite(im.convert('RGBA'),L).convert('RGB').save(f'formula-store-fotos-PREVIA/{n}.jpg',quality=88)
