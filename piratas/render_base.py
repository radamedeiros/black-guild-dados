import json, os, sys, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H,FPS=1080,1920,24; V='/tmp/v1/'; R=V+'rec/'; L='/mnt/user-data/uploads/lipsync/'
IN='/usr/share/fonts/opentype/inter/Inter-Black.otf'; CH='/home/claude/piratas/assets/chars/'
GOLD=(255,204,64); RED=(230,50,50); WHITE=(255,255,255); DARK=(20,12,8)
DUR=42.2
words=json.load(open(V+'words.json'))
_fc={}
def F(s):
    if s not in _fc: _fc[s]=ImageFont.truetype(IN,s)
    return _fc[s]
def T(d,xy,txt,s,fill=WHITE,stroke=None,anchor='mm'):
    d.text(xy,txt,font=F(s),fill=fill,stroke_width=stroke if stroke is not None else max(4,s//10),stroke_fill=DARK,anchor=anchor)
def pop(t0,t,dur=0.18):  # scale factor for pop-in
    if t<t0: return 0
    x=min(1,(t-t0)/dur); return 1.25-0.25*x if x<1 else 1.0
def text_pop(im,xy,txt,s,t0,t,fill=WHITE):
    k=pop(t0,t)
    if k==0: return
    d=ImageDraw.Draw(im); T(d,xy,txt,int(s*k),fill)
# --- recordings
_rc={}
def rec(name):
    if name not in _rc: _rc[name]=sorted(os.listdir(R+name))
    return _rc[name]
_img={}
def recframe(name,tl,start=0):
    fs=rec(name); i=int(start*12+tl*12); n=len(fs)
    if i>=n: i=n-1-((i-n)% max(1,n-1))  # hold-ish (bounce)
    i=max(0,min(n-1,i)); k=name+fs[i]
    if k not in _img:
        if len(_img)>60: _img.clear()
        _img[k]=Image.open(R+name+'/'+fs[i]).convert('RGB')
    return _img[k]
def kb(im,z0,z1,cx,cy,p):  # ken burns crop with nearest upscale
    z=z0+(z1-z0)*p; w,h=im.size; nw,nh=int(w/z),int(h/z)
    x=int(cx*w-nw/2); y=int(cy*h-nh/2); x=max(0,min(w-nw,x)); y=max(0,min(h-nh,y))
    return im.crop((x,y,x+nw,y+nh)).resize((W,H),Image.NEAREST)
def still(name):
    if name not in _img: _img[name]=Image.open(V+name).convert('RGB')
    return _img[name]
# --- Rada pngtuber
VOW={'a':'A','á':'A','â':'A','ã':'A','e':'E','é':'E','ê':'E','i':'I','í':'I','o':'O','ó':'O','ô':'O','õ':'O','u':'U','ú':'U'}
def mouth(t):
    for w,s,e in words:
        if s<=t<e:
            vs=[VOW[c] for c in w.lower() if c in VOW] or ['E']
            i=min(len(vs)-1,int((t-s)/(e-s)*len(vs))); return vs[i]
    return 'X'
_rd={}
def rada_img(pose,m,h):
    k=(pose,m,h)
    if k not in _rd:
        r=Image.open(f'{L}{pose}/rada_{pose}_{m}.png').convert('RGBA'); r=r.crop(r.getbbox())
        s=h/r.height; r=r.resize((int(r.width*s),h),Image.LANCZOS); _rd[k]=r
    return _rd[k]
def rada(im,pose,t,h=740,x=-40,ts=0):
    m=mouth(t)
    if m=='X' and (int(t*10)%37==0): m='blink_X'
    r=rada_img(pose,m,h)
    k=pop(ts,t,0.2) or 1; bob=int(6*math.sin(t*9)) if m!='X' else 0
    if k!=1: r=r.resize((int(r.width*k),int(r.height*k)))
    im.paste(r,(x,H-r.height+12+bob),r)
# --- UI helpers
def panel(im,box):
    o=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(o)
    d.rounded_rectangle(box,26,fill=(60,20,24,235),outline=GOLD,width=6); im.paste(o,(0,0),o)
def bar(im,x,y,w,h,frac,txt):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x-6,y-6,x+w+6,y+h+6),18,fill=DARK); d.rounded_rectangle((x,y,x+w,y+h),14,fill=(70,40,30))
    if frac>0: d.rounded_rectangle((x,y,x+max(28,int(w*frac)),y+h),14,fill=GOLD)
    T(d,(x+w//2,y+h//2),txt,52)
def vignette(im,k=0.5):
    if 'vig' not in _img:
        m=Image.new('L',(W,H),0); d=ImageDraw.Draw(m); d.ellipse((-250,-150,W+250,H+150),fill=255); _img['vig']=m.filter(ImageFilter.GaussianBlur(200))
    return Image.composite(im,ImageEnhance.Brightness(im).enhance(1-k),_img['vig'])
def flash(im,t,t0,dur=0.12):
    if t0<=t<t0+dur:
        a=1-(t-t0)/dur; return Image.blend(im,Image.new('RGB',im.size,WHITE),0.7*a)
    return im
def shake(im,t,t0,dur=0.3,amp=18):
    if t0<=t<t0+dur:
        a=amp*(1-(t-t0)/dur); dx=int(random.uniform(-a,a)); dy=int(random.uniform(-a,a))
        return im.transform(im.size,Image.AFFINE,(1,0,dx,0,1,dy),fillcolor=DARK)
    return im
_sp={}
def sprite(name,t,scale=7):
    k=(name,int(t*6)%4)
    if k not in _sp:
        sh=Image.open(CH+name+'.png').convert('RGBA'); f=sh.crop((k[1]*32,0,k[1]*32+32,32))
        _sp[k]=f.resize((32*scale,32*scale),Image.NEAREST)
    return _sp[k]
def caption(im,t):  # karaoke-ish: current word big at y 1500? (only key words) -> skip, we use headline texts
    pass
# --- scenes
def frame(t):
    if t<3.88:   # GANCHO
        p=t/3.88; im=kb(recframe('cap',t),1.9,2.4,0.5,0.47,p); im=vignette(im,0.55)
        im=shake(im,t,0.16,0.35,26)
        text_pop(im,(W//2,260),'0',300,0.16,t,RED)
        text_pop(im,(W//2,450),'TRIPULANTES',112,0.4,t)
        text_pop(im,(W//2,580),'Eu tô SOZINHO nessa ilha!',58,2.4,t,GOLD)
        rada(im,'pensando',t,760,-30); im=flash(im,t,0.16)
    elif t<9.95: # ilha no oceano
        tl=t-3.88; p=tl/6.07; im=kb(recframe('ilha',tl),1.9,1.15,0.5,0.5,p)
        d=ImageDraw.Draw(im)
        text_pop(im,(W//2,250),'MEU NAVIO AFUNDOU',78,4.08,t)
        text_pop(im,(W//2,360),'ilha deserta no meio do oceano',50,7.76,t,GOLD)
        rada(im,'bracos',t,740,-40,3.88)
    elif t<15.05: # e um jogo + chegada
        tl=t-9.95; im=kb(recframe('jang2',tl,4.4),1.25,1.45,0.5,0.5,tl/5.1)
        im=shake(im,t,11.44,0.3,20); text_pop(im,(W//2,280),'É UM JOGO!',130,11.44,t,GOLD)
        text_pop(im,(W//2,420),'quem me segue chega na praia',52,12.6,t)
        rada(im,'apontando',t,740,-60,9.95); im=flash(im,t,11.44)
    elif t<17.28: # meta
        tl=t-15.05; im=kb(still('w1.png'),1.05,1.15,0.5,0.5,tl/2.2)
        panel(im,(50,150,1030,560)); d=ImageDraw.Draw(im)
        text_pop(im,(W//2,235),'PRIMEIRA META',88,15.08,t,GOLD)
        text_pop(im,(W//2,345),'10 TRIPULANTES',104,16.0,t)
        if t>16.3: bar(im,110,425,860,86,0.0,'0 / 10')
        rada(im,'apontando',t,740,-60)
        im=flash(im,t,16.0)
    elif t<25.38: # evolucao
        stages=[(17.28,19.32,'f10',3,'COM 10','ACAMPAMENTO',1.0,1.3),(19.32,21.6,'f50',4,'COM 50','VILA DE PESCADORES',1.0,1.25),
                (21.6,23.28,'f250',5,'DEPOIS','PORTO PIRATA',1.0,1.2),(23.28,25.38,'f25k',6,'ATÉ A','CAPITAL DOS SETE MARES',1.4,1.9)]
        for a,b,n,_,l1,l2,z0,z1 in stages:
            if a<=t<b:
                tl=t-a; im=kb(recframe(n,tl),z0,z1,0.5,0.45,tl/(b-a))
                panel(im,(70,170,1010,420)); text_pop(im,(W//2,240),l1,64,a,t,GOLD); text_pop(im,(W//2,340),l2,(72 if len(l2)<20 else 60),a+0.1,t)
                im=flash(im,t,a,0.08); break
        rada(im,'bracos',t,740,-40,17.28)
    elif t<33.0: # como entrar
        tl=t-25.38; im=kb(recframe('cap',tl*0.6),1.5,1.7,0.5,0.45,tl/7.6); im=ImageEnhance.Brightness(im).enhance(0.5)
        panel(im,(50,140,1030,660))
        text_pop(im,(W//2,215),'COMO ENTRAR',92,25.38,t,GOLD)
        text_pop(im,(110,335),'1. ME SEGUE',76,26.56,t) if False else None
        d=ImageDraw.Draw(im)
        if t>=26.56: T(d,(110,335),'1. ME SEGUE',int(76*pop(26.56,t)),anchor='lm')
        if t>=27.28: T(d,(110,445),'2. COMENTA',int(76*pop(27.28,t)),anchor='lm')
        if t>=27.76: T(d,(W//2,570),'EMBARCAR + função',int(82*pop(27.76,t)),GOLD)
        roles=[(29.76,'Merchant','Cozinheiro'),(30.43,'SwordMan','Espadachim'),(31.2,'NobleWoman','Navegador(a)'),(32.24,'Nun','Médico(a)')]
        for i,(t0,sp,nm) in enumerate(roles):
            if t>=t0:
                cx=300+(i%2)*460; cy=820+(i//2)*330
                k=pop(t0,t); s=sprite(sp,t,int(20*k)); im.paste(s,(cx-s.width//2,cy-s.height//2-40),s)
                d=ImageDraw.Draw(im); T(d,(cx,cy+170),nm,52)
        rada(im,'joinha',t,700,-40,25.38)
        im=flash(im,t,27.76,0.08)
    elif t<35.56: # voce chega
        tl=t-33.0; im=kb(recframe('jang2',tl,6.6),1.35,1.6,0.5,0.47,tl/2.56)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((300,640,780,740),18,fill=(30,30,30),outline=GOLD,width=4); T(d,(540,690),'@VOCÊ · Cozinheiro',42,stroke=0)
        d.polygon([(510,740),(570,740),(540,780)],fill=GOLD)
        text_pop(im,(W//2,260),'VOCÊ CHEGA DE JANGADA',70,33.0,t,GOLD)
        text_pop(im,(W//2,370),'com seu nome no jogo!',56,34.4,t)
        rada(im,'comemorando',t,700,-60,33.0)
    elif t<37.45: # procurado
        tl=t-35.56; base=ImageEnhance.Brightness(kb(recframe('f250',tl),1.0,1.1,0.5,0.5,0)).enhance(0.55)
        pr=still('proc.png').crop((60,600,1020,1330)); z=1.0+0.08*tl/1.9
        pr=pr.resize((int(860*z),int(654*z)),Image.LANCZOS); im=base
        im.paste(pr,((W-pr.width)//2,420-int(30*tl)))
        text_pop(im,(W//2,260),'+ CARTAZ DE PROCURADO',70,35.68,t,GOLD)
        rada(im,'joinha',t,700,-40,35.56); im=flash(im,t,36.64,0.08)
    else: # CTA
        tl=t-37.45; im=vignette(ImageEnhance.Brightness(kb(recframe('f250',tl),1.1,1.35,0.5,0.45,min(1,tl/4.7))).enhance(0.75),0.45)
        text_pop(im,(W//2,260),'QUEM VAI SER O',76,37.5,t)
        text_pop(im,(W//2,390),'PRIMEIRO?',150,38.04,t,GOLD)
        text_pop(im,(W//2,520),'tripulante da história',58,38.6,t)
        k=pop(39.88,t)
        if k:
            pul=1+0.05*math.sin(t*10); s=k*pul; d=ImageDraw.Draw(im)
            bw,bh=int(760*s),int(150*s); cx,cy=W//2-20,760
            d.rounded_rectangle((cx-bw//2,cy-bh//2,cx+bw//2,cy+bh//2),34,fill=RED,outline=WHITE,width=7)
            T(d,(cx,cy),'Comenta EMBARCAR!',int(72*s))
        if t>=40.4: text_pop(im,(W//2,905),'+ sua função 🏴‍☠️'.replace(' 🏴‍☠️',''),56,40.4,t,GOLD)
        rada(im,'comemorando',t,720,-50,37.45); im=flash(im,t,38.04,0.1)
    return im
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='stills':
        for ts in sys.argv[2:]:
            frame(float(ts)).save(f'{V}t_{ts}.png')
        sys.exit()
    out=sys.argv[1]
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','19','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    n=int(DUR*FPS)
    for i in range(n):
        p.stdin.write(frame(i/FPS).convert('RGB').tobytes())
        if i%120==0: print(i,n,flush=True)
    p.stdin.close(); p.wait()
