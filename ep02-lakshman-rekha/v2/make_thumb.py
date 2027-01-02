from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
import numpy as np
W,H=1280,720
def cover(n,w,h):
    im=Image.open(f'images/clean2x/{n}.png').convert('RGB'); s=max(w/im.width,h/im.height)
    im=im.resize((int(im.width*s+1),int(im.height*s+1)),Image.LANCZOS); x=(im.width-w)//2; y=(im.height-h)//2
    return im.crop((x,y,x+w,y+h))
L=cover('bg_pyre',W,H); R=cover('bg_dark_halo',W,H)
m=np.clip((np.arange(W)-560)/160,0,1)[None,:].repeat(H,0); mask=Image.fromarray((m*255).astype('uint8'))
bg=Image.composite(R,L,mask); bg=ImageEnhance.Contrast(bg).enhance(1.15)
# vignette
yy,xx=np.mgrid[0:H,0:W]; v=1-0.55*(((xx-W/2)/(W/1.3))**2+((yy-H/2)/(H/1.2))**2)
bg=Image.fromarray((np.asarray(bg)*np.clip(v,0,1)[...,None]).astype('uint8'))
def sprite(n,h,flip=False):
    s=Image.open(f'images/sprites/{n}.png').convert('RGBA'); s=s.resize((int(s.width*h/s.height),h),Image.LANCZOS)
    return s.transpose(Image.FLIP_LEFT_RIGHT) if flip else s
def glow(base,s,pos,col,r=28,k=1.6):
    gl=Image.new('L',base.size,0); gl.paste(s.split()[3],pos); gl=gl.filter(ImageFilter.GaussianBlur(r))
    layer=Image.new('RGB',base.size,col); gl=gl.point(lambda p:min(255,int(p*k)))
    return ImageChops.screen(base,Image.composite(layer,Image.new('RGB',base.size,0),gl))
sita=sprite('char_sita_B',640); shadow=sprite('char_shadow_sita_B',640,flip=True)
ps=(230,H-610); ph=(W-shadow.width-150,H-610)
bg=glow(bg,sita,ps,(255,170,40)); bg=glow(bg,shadow,ph,(80,170,255))
bg=bg.convert('RGBA'); bg.alpha_composite(sita,ps); bg.alpha_composite(shadow,ph); bg=bg.convert('RGB')
d=ImageDraw.Draw(bg)
def F(n,sz,wt):
    f=ImageFont.truetype('fonts/'+n,sz)
    try:
        ax=f.get_variation_axes(); f.set_variation_by_axes([min(max(wt,a['minimum']),a['maximum']) for a in ax])
    except Exception as e: print('novar',n,e)
    return f
fb=F('NotoSansDevanagari.ttf',118,900)
fs=F('NotoSansDevanagari.ttf',52,800)
def txt(xy,t,f,fill,anchor='mm',sw=10):
    d.text(xy,t,font=f,fill=fill,anchor=anchor,stroke_width=sw,stroke_fill=(0,0,0))
txt((300,120),'असली',fb,(255,206,60)); txt((W-300,120),'छाया?',fb,(140,215,255))
# red badge center-bottom
bt='रावण किसे ले गया?'; bb=d.textbbox((0,0),bt,font=fs,anchor='lt')
bw=bb[2]-bb[0]+60; bx=(W-bw)//2; by=H-112
d.rounded_rectangle((bx,by,bx+bw,by+86),18,fill=(200,20,20),outline=(255,255,255),width=4)
d.text((W//2,by+43),bt,font=fs,fill='white',anchor='mm')
txt((W//2,360),'VS',F('Cinzel.ttf',90,900),(255,255,255),sw=8)
bg.save('final/thumbnail.jpg',quality=92); bg.save('chk_thumb.jpg',quality=85)
