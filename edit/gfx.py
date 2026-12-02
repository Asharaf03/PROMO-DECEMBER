# Renders caption + card overlay as raw RGBA frames to stdout.
import sys,json,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S=sys.argv[1]; sys.path.insert(0,f'{S}/scripts'); from spec import CAPS,CARDS
W,H,FPS=1080,1920,30
F=lambda w,s: ImageFont.truetype(f'{S}/fonts/ttf/Montserrat-{ {600:700}.get(w,w) }.ttf',s)
BLUE=(40,62,190,255); NAVY=(28,40,120,255); GRAY=(150,156,168,255); WHITE=(255,255,255,255)
segs=json.load(open(f'{S}/work/map.json'))['segs']
def o2n(t):
    n=0
    for a,b in segs:
        if t>=b: n+=b-a
        elif t>=a: return n+t-a
        else: return n
    return n
DUR=o2n(1e9); NF=round(DUR*FPS)

def text_img(txt,font,fill=WHITE,box=None,pad=(22,10),shadow=True):
    l,t,r,b=font.getbbox(txt); tw,th=r-l,b-t
    pw,ph=(pad if box else (0,0))
    m=24
    im=Image.new('RGBA',(tw+2*pw+2*m,th+2*ph+2*m),(0,0,0,0))
    d=ImageDraw.Draw(im)
    if box:
        if shadow:
            sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle([m,m+6,m+tw+2*pw,m+th+2*ph+6],fill=(0,0,0,110))
            im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(8))); d=ImageDraw.Draw(im)
        d.rectangle([m,m,m+tw+2*pw,m+th+2*ph],fill=box)
    elif shadow:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((m-l,m-t+4),txt,font=font,fill=(0,0,0,170))
        im=Image.alpha_composite(im,sh.filter(ImageFilter.GaussianBlur(7))); d=ImageDraw.Draw(im)
    d.text((m+pw-l,m+ph-t),txt,font=font,fill=fill)
    return im

def big_line(txt,boxed,size=118,maxw=1000):
    words=txt.split(' ')
    while True:
        f=F(900,size)
        if boxed and len(words)>1: parts=[(' '.join(words[:-1]),None),(words[-1],BLUE)]
        else: parts=[(txt,BLUE if boxed else None)]
        ims=[text_img(p,f,box=bx) for p,bx in parts]
        gap=-30
        tw=sum(i.width for i in ims)+gap*(len(ims)-1)
        if tw<=maxw+48 or size<60: break
        size-=6
    hh=max(i.height for i in ims); out=Image.new('RGBA',(tw,hh),(0,0,0,0)); x=0
    for i in ims: out.alpha_composite(i,(x,(hh-i.height)//2)); x+=i.width+gap
    return out

# ---------- captions ----------
caps=[]
for a,b,small,big,boxed in CAPS:
    s=text_img(small,F(700,44)) if small else None
    g=big_line(big,boxed)
    caps.append((round(o2n(a)*FPS),round(o2n(b)*FPS),s,g))

def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def paste_scaled(canvas,im,cx,cy,sc,alpha):
    if sc!=1: im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.BILINEAR)
    if alpha<1:
        a=im.getchannel('A').point(lambda v:int(v*alpha)); im=im.copy(); im.putalpha(a)
    canvas.alpha_composite(im,(int(cx-im.width/2),int(cy-im.height/2)))

# ---------- cards ----------
def bg():
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; c=int(248-18*k); d.line([(0,y),(W,y)],fill=(c,c+1,c+4,255))
    v=Image.new('L',(W,H),0); ImageDraw.Draw(v).ellipse([-300,-200,W+300,H+200],fill=255)
    v=v.filter(ImageFilter.GaussianBlur(220))
    dark=Image.new('RGBA',(W,H),(200,204,212,255)); dark.putalpha(v.point(lambda x:255-x))
    im.alpha_composite(dark); return im
BG=bg()
def small_dark(t,size=42,w=600,col=(70,74,86,255)): return text_img(t,F(w,size),fill=col,shadow=False)
def big_box(t,size=120): return text_img(t,F(900,size),box=BLUE,pad=(30,14))
def big_navy(t,size=120): return text_img(t,F(900,size),fill=NAVY,shadow=False)
def pill(t,size=38):
    f=F(700,size); l,tp,r,b=f.getbbox(t); w,h=r-l+70,b-tp+36
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([20,20,20+w,20+h],radius=h//2,fill=WHITE,outline=NAVY,width=4)
    d.text((20+35-l,20+18-tp),t,font=f,fill=NAVY); return im
def struck(t,size=110):
    im=text_img(t,F(900,size),fill=GRAY,shadow=False); d=ImageDraw.Draw(im)
    d.line([(20,im.height//2+4),(im.width-20,im.height//2-4)],fill=(220,50,60,255),width=12); return im
def list_item(n,t,w=820,h=150):
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle([24,30,w+16,h+26],18,fill=(0,0,0,70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d=ImageDraw.Draw(im); d.rounded_rectangle([20,20,w+20,h+20],18,fill=WHITE)
    d.rectangle([20,20,30,h+20],fill=BLUE)
    cx,cy=20+90,20+h//2; d.ellipse([cx-42,cy-42,cx+42,cy+42],fill=BLUE)
    d.line([(cx-20,cy+2),(cx-5,cy+17),(cx+22,cy-14)],fill=WHITE,width=10)
    f=F(800,46); l,tp,r,b=f.getbbox(t); d.text((20+170-l,cy-(b-tp)//2-tp),t,font=f,fill=NAVY)
    d.text((w-20,34),f'0{n}',font=F(700,24),fill=GRAY); return im
def calendar(s=230):
    im=Image.new('RGBA',(s+40,s+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([20,40,20+s,20+s],26,fill=WHITE,outline=BLUE,width=8)
    d.rounded_rectangle([20,40,20+s,40+s*0.3],26,fill=BLUE); d.rectangle([20,40+s*0.18,20+s,40+s*0.3],fill=BLUE)
    for x in (20+s*0.3,20+s*0.7): d.rounded_rectangle([x-9,16,x+9,70],8,fill=NAVY)
    for r in range(2):
        for c in range(3):
            x=20+s*0.22+c*s*0.28; y=40+s*0.48+r*s*0.24; d.rounded_rectangle([x-18,y-14,x+18,y+14],6,fill=(200,208,235,255) if (r,c)!=(1,2) else BLUE)
    return im
# card = list of (element, cy, delay_frames)
CARD_EL={
 'price1':[(small_dark('harga asal'),560,0),(struck('RM499'),680,2),(small_dark('promo disember'),880,8),(big_box('RM399',170),1040,10),(pill('MD Victory Premium'),1300,16)],
 'free_case':[(small_dark('dapat sekali dengan'),600,0),(big_box('FREE',170),760,3),(big_navy('PU LEATHER',96),960,7),(big_navy('CASE',96),1070,9),(pill('harga asal RM180'),1260,14)],
 'free_ext':[(small_dark('bonus lagi'),600,0),(big_box('FREE',170),760,3),(big_navy('EXTENSION',100),960,7),(big_navy('6 INCI',100),1075,9),(pill('harga asal RM39'),1260,14)],
 'bundle2':[(small_dark('MD Victory 13 Plus'),520,0),(big_box('RM499',130),650,2),(small_dark('dah termasuk',40),790,6),(list_item(1,'PU LEATHER CASE'),930,9),(list_item(2,'EXTENSION 6 INCI'),1100,13),(list_item(3,'RING TITANIUM'),1270,17)],
 'ring':[(small_dark('siap datang dengan'),600,0),(big_navy('RING',120),740,3),(big_box('TITANIUM',120),880,6),(pill('harga asal RM199'),1060,11),(small_dark('dah include sekali!',46,800,NAVY),1190,15)],
 'dates':[(calendar(),620,0),(small_dark('promosi sah'),830,4),(big_navy('1 - 31',150),960,7),(big_box('DISEMBER',130),1120,10),(small_dark('di semua cawangan',40),1290,15),(small_dark('IMMORTAL CUE',48,900,NAVY),1350,17)],
}
cards=[(round(o2n(a)*FPS),round(o2n(b)*FPS),CARD_EL[k]) for a,b,k in CARDS]

out=sys.stdout.buffer
empty=Image.new('RGBA',(W,H),(0,0,0,0))
for fr in range(NF):
    canvas=None
    for f0,f1,els in cards:
        if f0<=fr<f1:
            canvas=BG.copy(); lf=fr-f0
            for im,cy,dl in els:
                p=(lf-dl)/5
                if p<=0: continue
                paste_scaled(canvas,im,W/2,cy,1.18-0.18*ease(p),min(1,p*1.6))
            break
    if canvas is None:
        canvas=empty.copy()
        for f0,f1,s,g in caps:
            if f0<=fr<f1:
                lf=fr-f0
                if s: paste_scaled(canvas,s,W/2,250,1.0,min(1,(lf+1)/3))
                p=(lf-1)/4
                if p>0: paste_scaled(canvas,g,W/2,360,1.25-0.25*ease(p),min(1,p*1.8))
        # end fade to black
    if fr>NF-10:
        blk=Image.new('RGBA',(W,H),(0,0,0,int(255*(fr-(NF-10))/10))); canvas.alpha_composite(blk)
    out.write(canvas.tobytes())
