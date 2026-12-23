# složí 40 snímků pohybu do jednoho obrázku: vlevo stálá světla, vpravo oheň
from PIL import Image
for z,jm,w,h,sl,ra in (('s','sklenka',400,340,5,8),('k','kniha',600,320,3,14)):
    m=Image.new('RGB',(w*sl*2,h*ra))
    for j,n in enumerate(('stale','ohne')):
        for i in range(40):
            o=Image.open(f'pohyb/{z}_{n}_{i:02d}.webp').convert('RGB'); assert o.size==(w,h),o.size; m.paste(o,(j*w*sl+i%sl*w,i//sl*h))
    m.save(f'/home/claude/whisky/zatisi/{jm}.webp',quality=86,method=4); print(m.size)
