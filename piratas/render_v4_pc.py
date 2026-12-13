#!/usr/bin/env python3
import os,sys,json,math,subprocess,io
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance

SCRIPT_DIR=os.path.dirname(os.path.abspath(__file__))
IN=os.environ.get('IN',SCRIPT_DIR)
OUT=os.environ.get('OUT',os.path.join(SCRIPT_DIR,'out'))
FFMPEG=os.environ.get('FFMPEG','ffmpeg')
os.makedirs(OUT,exist_ok=True)
W,H,FPS=1080,1920,24
FONT=os.path.join(IN,'Inter-Black.otf')
GAME=os.path.join(IN,'game_bg4.mp4')
NARR=os.path.join(IN,'narration_v4.mp3')
MUS=os.path.join(IN,'mus_camp.mp3')
GOLD=(255,204,64);RED=(230,50,50);WHITE=(255,255,255);DARK=(20,12,8)

words_path=os.path.join(IN,'words4.json')
words=json.load(open(words_path)) if os.path.exists(words_path) else []

_fc={};_ic={}
def F(s):
    if s not in _fc:_fc[s]=ImageFont.truetype(FONT,s)
    return _fc[s]
def T(d,xy,txt,s,fill=WHITE,stroke=None,anchor='mm'):
    d.text(xy,txt,font=F(s),fill=fill,stroke_width=stroke if stroke is not None else max(4,s//10),stroke_fill=DARK,anchor=anchor)
def pop(t0,t,dur=0.18):
    if t<t0:return 0
    x=min(1,(t-t0)/dur);return 1.25-0.25*x if x<1 else 1.0
def text_pop(im,xy,txt,s,t0,t,fill=WHITE):
    k=pop(t0,t)
    if k==0:return
    d=ImageDraw.Draw(im);T(d,xy,txt,int(s*k),fill)
def panel(im,box):
    o=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(o)
    d.rounded_rectangle(box,26,fill=(60,20,24,235),outline=GOLD,width=6);im.paste(o,(0,0),o)
def bar(im,x,y,w,h,frac,txt):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((x-6,y-6,x+w+6,y+h+6),18,fill=DARK);d.rounded_rectangle((x,y,x+w,y+h),14,fill=(70,40,30))
    if frac>0:d.rounded_rectangle((x,y,x+max(28,int(w*frac)),y+h),14,fill=GOLD)
    T(d,(x+w//2,y+h//2),txt,52)
def vignette(im,k=0.5):
    if'vig'not in _ic:
        m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);d.ellipse((-250,-150,W+250,H+150),fill=255);_ic['vig']=m.filter(ImageFilter.GaussianBlur(200))
    return Image.composite(im,ImageEnhance.Brightness(im).enhance(1-k),_ic['vig'])
def flash(im,t,t0,dur=0.12):
    if t0<=t<t0+dur:
        a=1-(t-t0)/dur;return Image.blend(im,Image.new('RGB',im.size,WHITE),0.7*a)
    return im
def shake(im,t,amp=0.05,t0=0,hz=24):
    if t<t0:return im
    dx=int(W*amp*math.sin((t-t0)*hz*2*math.pi));dy=int(H*amp*math.cos((t-t0)*hz*2*math.pi+1))
    dx=max(-W//20,min(W//20,dx));dy=max(-H//20,min(H//20,dy))
    r=Image.new('RGB',im.size,DARK);r.paste(im,(dx,dy));return r

def topband(im,h=470):
    g=Image.new('L',(1,h));g.putdata([int(170*(1-y/h)**0.8) for y in range(h)])
    g=g.resize((W,h));blk=Image.new('RGB',(W,h),(10,6,14));im.paste(blk,(0,0),g);return im

_sp4={}
def pirata(name,t,scale=9):
    fr=int(t*6)%4;k=(name,fr)
    if k not in _sp4:
        sh=Image.open(os.path.join(IN,name+'.png')).convert('RGBA')
        f=sh.crop((fr*32,0,fr*32+32,32));_sp4[k]=f.resize((32*scale,32*scale),Image.NEAREST)
    return _sp4[k]

def tag4(im,cx,y,name,func,col):
    d=ImageDraw.Draw(im);txt=f'{name}  ·  {func}'
    fnt=F(42);w=d.textlength(txt,font=fnt)+60
    d.rounded_rectangle((cx-w/2,y,cx+w/2,y+72),16,fill=(25,18,22),outline=col,width=5)
    d.text((cx-w/2+30,y+14),txt,font=fnt,fill=WHITE)
    d.polygon([(cx-18,y+72),(cx+18,y+72),(cx,y+100)],fill=col)

def prog_bar4(im,t,frac,label,y=1150):
    panel(im,(60,y,1020,y+190));d=ImageDraw.Draw(im)
    T(d,(W//2,y+42),'VILA DE PESCADORES',48,GOLD)
    bar(im,110,y+90,840,76,frac,label)

B={'s2':3.2,'s3':7.92,'s4':16.08,'s5':20.16,'s6':26.046,'end':32.72,
   'saback':7.92,'pedro':10.24,'brayan':12.72,'levi':16.08,'emb':26.046}
DUR=B['end']+0.6
MEMBERS=[
    ('saback','Domador','PirataPistola',(100,200,50)),
    ('pedro','Espadachim','PirataEspada',(220,150,50)),
    ('Brayan','Mago de Luz','PirataEspada',(160,90,220)),
    ('Levi','Monstro','PirataChapeu',(200,50,200)),
]
MTIMES=[B['saback'],B['pedro'],B['brayan'],B['levi']]

print('Extraindo frames do jogo...')
fd=os.path.join(OUT,'_frames');os.makedirs(fd,exist_ok=True)
subprocess.run([FFMPEG,'-y','-i',GAME,'-vf',f'fps={FPS},scale={W}:{H}:flags=neighbor',
    '-f','image2','-q:v','3',os.path.join(fd,'f%05d.jpg')],check=True,capture_output=True)
ff_list=sorted(os.listdir(fd));print(f'  {len(ff_list)} frames')

def gf(i):
    p=os.path.join(fd,ff_list[min(i,len(ff_list)-1)])
    return Image.open(p).convert('RGB')

N=int(DUR*FPS)
outp=os.path.join(OUT,'final_v4.mp4')
ff=subprocess.Popen([FFMPEG,'-y','-v','error',
    '-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-',
    '-i',NARR,'-i',MUS,
    '-filter_complex',f'[1:a]volume=1.0[v];[2:a]volume=0.14,afade=t=out:st={DUR-2}:d=2[m];[v][m]amix=inputs=2:duration=first[a]',
    '-map','0:v','-map','[a]',
    '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-shortest',outp],
    stdin=subprocess.PIPE,stderr=subprocess.PIPE)

for fi in range(N):
    t=fi/FPS
    if t<B['s2']:
        im=gf(fi).copy();im=vignette(im,0.4);im=shake(im,t,0.05,0.3,24)
        k1=pop(0.07,t,0.12)
        if k1:
            d=ImageDraw.Draw(im)
            T(d,(W//2,320),'VINTE E UM',int(140*k1),GOLD)
            T(d,(W//2,490),'PIRATAS!',int(170*k1),RED)
        text_pop(im,(W//2,720),'12 na tripulacao',60,1.6,t)
        im=flash(im,t,0.07)
    elif t<B['s3']:
        im=gf(fi).copy();im=vignette(im,0.35)
        text_pop(im,(W//2,300),'O Capitao desceu',68,B['s2']+0.3,t)
        text_pop(im,(W//2,410),'do navio...',68,B['s2']+1.2,t)
        text_pop(im,(W//2,580),'para o ACAMPAMENTO!',72,B['s2']+2.0,t,GOLD)
    elif t<B['s4']:
        im=gf(fi).copy();im=topband(im)
        active=-1
        for i,mt in enumerate(MTIMES[:3]):
            if t>=mt:active=i
        if active>=0:
            nm,func,sprite_name,col=MEMBERS[active];t0=MTIMES[active]
            sp=pirata(sprite_name,t,scale=10);k=pop(t0,t,0.22)
            hh=int(sp.height*k)
            if hh>4:
                sp2=sp.resize((int(sp.width*hh/sp.height),hh),Image.NEAREST)
                im.paste(sp2,(W//2-sp2.width//2,900-hh),sp2)
            if k>=0.8:tag4(im,W//2,940,nm,func,col)
            text_pop(im,(W//2,300),nm.upper()+'!',110,t0,t,col)
            text_pop(im,(W//2,440),'o '+func+'!',70,t0+0.3,t)
    elif t<B['s5']:
        im=gf(fi).copy();im=vignette(im,0.5)
        nm,func,sprite_name,col=MEMBERS[3]
        sp=pirata(sprite_name,t,scale=14);k=pop(B['levi'],t,0.25)
        hh=int(sp.height*k)
        if hh>4:
            sp2=sp.resize((int(sp.width*hh/sp.height),hh),Image.NEAREST)
            im.paste(sp2,(W//2-sp2.width//2,950-hh),sp2)
        if k>=0.5:tag4(im,W//2,980,nm,func,col)
        kl=pop(B['levi'],t,0.3)
        if kl:
            d=ImageDraw.Draw(im)
            T(d,(W//2,260),'LEVI',int(220*kl),fill=col)
        text_pop(im,(W//2,500),'O MONSTRO!',90,B['levi']+0.5,t,col)
        text_pop(im,(W//2,620),'vindo do Japao!',60,B['levi']+1.5,t)
    elif t<B['s6']:
        im=gf(fi).copy();im=vignette(im,0.4)
        text_pop(im,(W//2,280),'A ilha tem',68,B['s5'],t)
        k_num=pop(B['s5']+0.5,t,0.3)
        if k_num:
            d=ImageDraw.Draw(im)
            T(d,(W//2,440),'21 seguidores!',int(100*k_num),GOLD)
        fill=min(0.42,0.42*pop(B['s5']+1.0,t,2.0))
        prog_bar4(im,t,fill,'21 / 50',y=600)
        text_pop(im,(W//2,850),'faltam 29 pra Vila de Pescadores!',54,B['s5']+2.5,t,RED)
    else:
        im=gf(fi).copy();im=vignette(im,0.4)
        text_pop(im,(W//2,260),'quer entrar na tripulacao?',60,B['s6'],t)
        text_pop(im,(W//2,370),'segue @westguild',68,B['s6']+1.5,t,GOLD)
        k=pop(B['emb'],t)
        if k:
            pul=1+0.05*math.sin(t*10);s=k*pul
            d=ImageDraw.Draw(im)
            bw,bh=int(820*s),int(140*s);cx2,cy=W//2,650
            d.rounded_rectangle((cx2-bw//2,cy-bh//2,cx2+bw//2,cy+bh//2),32,fill=RED,outline=WHITE,width=7)
            T(d,(cx2,cy),'Comenta EMBARCAR!',int(68*s))
            text_pop(im,(W//2,790),'+ sua funcao',58,B['emb']+0.4,t,GOLD)
        text_pop(im,(W//2,1350),'A aventura comeca agora!',62,30.5,t,RED)
        im=flash(im,t,B['s6'],0.1)

    buf=io.BytesIO();im.convert('RGB').save(buf,format='JPEG',quality=88);ff.stdin.write(buf.getvalue())
    if fi%100==0:print(f'  frame {fi}/{N} t={t:.1f}s')

ff.stdin.close();ff.stderr.read();ff.wait()
print(f'Pronto: {outp}')
if os.path.exists(outp):print(f'  bytes: {os.path.getsize(outp):,}')
