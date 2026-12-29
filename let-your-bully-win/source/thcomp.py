from comp import *
from PIL import ImageEnhance
b=Image.open('th_b_b.png').convert('RGB').resize((W,H)).filter(ImageFilter.GaussianBlur(5));b=ImageEnhance.Brightness(b).enhance(.62)
f=Image.open('th_b_f.png').resize((W,H));l=Image.new('L',(W,H));cx,cy=960,650
y,x=np.mgrid[0:H,0:W];g=np.clip(1-np.hypot((x-820)/900,(y-640)/620),0,1)**1.2;b=Image.composite(Image.new('RGB',(W,H),(120,170,255)),b,Image.fromarray((g*150).astype('uint8')))
# scoreboard hanging from the roof
B=Image.new('RGBA',(1120,470));d=ImageDraw.Draw(B)
for q in(190,920): d.rectangle((q-9,0,q+9,90),fill='#0d0820')
d.rounded_rectangle((20,70,1100,450),34,fill='#0d0820',outline='#f2b632',width=16)
d.text((285,140),'YOU',font=fnt('l',84),fill='white',anchor='mm');d.text((770,140),'BULLY',font=fnt('l',84),fill='white',anchor='mm')
d.text((285,312),'0',font=fnt('a',250),fill='#ff4a4a',anchor='mm');d.text((770,312),'1,000',font=fnt('a',250),fill='#ffd84a',anchor='mm');d.rectangle((474,180,482,420),fill='#4b4180')
B=B.rotate(3,Image.BICUBIC,expand=True);b.paste(B,(300,-62),B)
al=f.split()[3];o=al.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.5));b.paste(Image.new('RGB',(W,H),(255,255,255)),mask=o);b.paste(f,mask=al)
im=b;lines(im,(.36,.6),34,3,.62)
im=ImageEnhance.Color(im).enhance(1.18);im=ImageEnhance.Contrast(im).enhance(1.05);im.save('thumb_full.png');im.resize((1280,720),Image.LANCZOS).save('../film/thumbnail.jpg',quality=93)
S=Image.new('RGB',(1280+320,720));S.paste(im.resize((1280,720)),(0,0));S.paste(im.resize((168,94),Image.LANCZOS),(1300,20));S.save('thp.png')
