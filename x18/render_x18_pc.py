#!/usr/bin/env python3
import os,sys,subprocess,io
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance

SCRIPT_DIR=os.path.dirname(os.path.abspath(__file__))
IN=os.environ.get('IN',SCRIPT_DIR)
OUT=os.environ.get('OUT',os.path.join(SCRIPT_DIR,'out'))
FFMPEG=os.environ.get('FFMPEG','ffmpeg')
os.makedirs(OUT,exist_ok=True)
W,H,FPS=1080,1920,24
DUR=50.08
FONT=os.path.join(IN,'Inter-Black.otf')
GAME=os.path.join(IN,'game_bg_x18.mp4')
NARR=os.path.join(IN,'narration.mp3')
MUS=os.path.join(IN,'mus_camp.mp3')
GOLD=(255,204,64);RED=(230,50,50);WHITE=(255,255,255);DARK=(20,12,8)
MATILHA=(192,203,220);GRAY=(160,160,160)

_fc={};_ic={}
def F(s):
    if s not in _fc:_fc[s]=ImageFont.truetype(FONT,s)
    return _fc[s]
def T(d,xy,txt,s,fill=WHITE,stroke=None,anchor='mm'):
    d.text(xy,txt,font=F(s),fill=fill,stroke_width=stroke if stroke is not None else max(4,s//10),stroke_fill=DARK,anchor=anchor)
def pop(t0,t,dur=0.18):
    if t<t0:return 0
    x=min(1,(t-t0)/dur);return 1.25-0.25*x if x<1 else 1.0
def panel(im,box):
    o=Image.new('RGBA',im.size,(0,0,0,0));d=ImageDraw.Draw(o)
    d.rounded_rectangle(box,26,fill=(30,15,10,230),outline=GOLD,width=5)
    im.paste(o,(0,0),o)
def vig(im):
    if'v'not in _ic:
        m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
        d.ellipse((-250,-150,W+250,H+150),fill=255)
        _ic['v']=m.filter(ImageFilter.GaussianBlur(200))
    return Image.composite(im,ImageEnhance.Brightness(im).enhance(0.65),_ic['v'])

def spr(name,t):
    if name not in _ic:
        s=Image.open(os.path.join(IN,name+'.png')).convert('RGBA')
        cols=s.width//32;_ic[name]=[s.crop((c*32,0,(c+1)*32,32)) for c in range(max(1,cols))]
    fr=_ic[name];fi=int(t*8)%len(fr);return fr[fi]
def draw_m(im,sn,label,x,y,t,sz=180,tin=0):
    k=pop(tin,t,0.2)
    if k<0.05:return
    sp=spr(sn,t);ss=int(sz*k)
    if ss<4:return
    sr=sp.resize((ss,ss),Image.NEAREST)
    im.paste(sr,(x-ss//2,max(0,y-ss)),sr)
    d=ImageDraw.Draw(im);T(d,(x,y+10),label,int(44*k),fill=GOLD,anchor='mt')

SCENES=[
    (0,'hook'),(2.56,'intro'),(7.44,'missao'),(12.96,'matilha'),
    (17.36,'puroosso'),(21.52,'trilha'),(25.52,'lucas'),(29.12,'torcida'),
    (32.84,'trala'),(34.72,'everton'),(36.28,'juntos'),(39.52,'cta')
]
def scene(t):
    s='hook'
    for ts,n in SCENES:
        if t>=ts:s=n
    return s

print('Extraindo frames...')
fd=os.path.join(OUT,'_frames');os.makedirs(fd,exist_ok=True)
subprocess.run([FFMPEG,'-y','-i',GAME,'-vf',f'fps={FPS},scale={W}:{H}:flags=neighbor',
    '-f','image2','-q:v','3',os.path.join(fd,'f%05d.jpg')],check=True,capture_output=True)
ff_list=sorted(os.listdir(fd));print(f'  {len(ff_list)} frames')

def gf(i):
    p=os.path.join(fd,ff_list[min(i,len(ff_list)-1)])
    return Image.open(p).convert('RGB')

N=int(DUR*FPS)
outp=os.path.join(OUT,'final_x18.mp4')
ff=subprocess.Popen([FFMPEG,'-y','-v','error',
    '-f','image2pipe','-c:v','mjpeg','-r',str(FPS),'-i','-',
    '-i',NARR,'-i',MUS,
    '-filter_complex',f'[1:a]volume=1.0[v];[2:a]volume=0.14,afade=t=out:st={DUR-2}:d=2[m];[v][m]amix=inputs=2:duration=first[a]',
    '-map','0:v','-map','[a]',
    '-c:v','libx264','-preset','medium','-crf','23','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-shortest',outp],
    stdin=subprocess.PIPE,stderr=subprocess.PIPE)

sc_st={};prev_sc=None
for fi in range(N):
    t=fi/FPS;sc=scene(t)
    if sc!=prev_sc:sc_st[sc]=t;prev_sc=sc
    st=sc_st.get(sc,t);sp=t-st
    im=gf(fi).copy();im=vig(im);d=ImageDraw.Draw(im)
    if sc=='hook':
        k=pop(0,t,0.15)
        if k>0:
            T(d,(W//2,320),'A MATILHA',int(130*k),fill=GOLD)
            T(d,(W//2,460),'SAIU NA',int(104*k),fill=WHITE)
            T(d,(W//2,580),'CACADA!',int(117*k),fill=RED)
    elif sc=='intro':
        k=pop(st,t,0.2)
        T(d,(W//2,300),'2.002 INSCRITOS',int(80*k),fill=GOLD)
        T(d,(W//2,400),'Black Guild',int(60*k),fill=WHITE)
        if sp>1.5:T(d,(W//2,200),'MAIOR MISSAO DA GUILDA',int(55*pop(st+1.5,t,0.2)),fill=RED)
    elif sc=='missao':
        panel(im,(60,180,W-60,480))
        T(d,(W//2,230),'QUADRO DE MISSOES',56,fill=GOLD)
        T(d,(W//2,310),'Missao Rank B',68,fill=WHITE)
        T(d,(W//2,390),'Conter a Matilha',54,fill=MATILHA)
        T(d,(W//2,450),'nas Montanhas do Norte!',48,fill=WHITE)
    elif sc=='matilha':
        pos=[(270,750),(810,750),(270,1150),(810,1150)]
        sprs=[('Lucas','ArcherMan',12.96),('Eliezio','ArcherMan',13.6),('Viper','BanditThug',14.32),('Senhor M','Thief',14.8)]
        for i,(nm,sn,ts) in enumerate(sprs):
            if t>=ts:draw_m(im,sn,nm,pos[i][0],pos[i][1],t,160,ts)
        T(d,(W//2,220),'A MATILHA',90,fill=MATILHA)
        T(d,(W//2,320),'avanca pelo mapa!',54,fill=WHITE)
    elif sc=='puroosso':
        draw_m(im,'HalberdMan','PuroOsso',W//2,H-500,t,220,st)
        panel(im,(80,160,W-80,380))
        T(d,(W//2,220),'PUROOSSO',80,fill=GOLD)
        T(d,(W//2,310),'protege a retaguarda',52,fill=WHITE)
        T(d,(W//2,370),'Sempre lembrado',46,fill=GRAY)
    elif sc=='trilha':
        T(d,(W//2,220),'TRILHA DO LOBO ALFA',72,fill=RED)
        T(d,(W//2,320),'O Alfa aparece!',58,fill=WHITE)
        for i,nm in enumerate(['Lucas','Eliezio','Viper','Senhor M']):
            sprs2={'Lucas':'ArcherMan','Eliezio':'ArcherMan','Viper':'BanditThug','Senhor M':'Thief'}
            draw_m(im,sprs2[nm],nm,190+i*230,H-650,t,140,st+i*0.3)
    elif sc=='lucas':
        draw_m(im,'ArcherMan','LUCAS',W//2,H-400,t,280,st)
        T(d,(W//2,230),'LUCAS VEM',100,fill=GOLD)
        T(d,(W//2,350),'COM TUDO!',90,fill=RED)
        T(d,(W//2,460),'O Domador tenta domar',50,fill=WHITE)
        T(d,(W//2,530),'o Lobo Alfa!',56,fill=MATILHA)
    elif sc=='torcida':
        T(d,(W//2,260),'Vai conseguir?',76,fill=GOLD)
        T(d,(W//2,370),'A guilda toda',62,fill=WHITE)
        T(d,(W//2,450),'ta na torcida!',68,fill=RED)
    elif sc=='trala':
        draw_m(im,'Bandit','Tralalitrico',W//2,H-500,t,180,st)
        T(d,(W//2,250),'Enquanto isso...',60,fill=WHITE)
        T(d,(W//2,340),'pescando no rio',56,fill=GOLD)
    elif sc=='everton':
        draw_m(im,'SwordMan','Everton',W//2,H-500,t,180,st)
        T(d,(W//2,250),'Everton vai',60,fill=WHITE)
        T(d,(W//2,340),'ate o poco',56,fill=GOLD)
    elif sc=='juntos':
        T(d,(W//2,300),'2.002 INSCRITOS',90,fill=GOLD)
        T(d,(W//2,420),'escrevem essa',66,fill=WHITE)
        T(d,(W//2,500),'historia junto!',70,fill=RED)
    elif sc=='cta':
        panel(im,(40,H-620,W-40,H-100))
        T(d,(W//2,H-580),'COMENTA se o Lucas',54,fill=WHITE)
        T(d,(W//2,H-510),'vai domar o Lobo Alfa!',56,fill=GOLD)
        ke=pop(43.28,t,0.2)
        if ke>0:
            T(d,(W//2,H-410),'Escreve ENTREI',int(58*ke),fill=WHITE)
            T(d,(W//2,H-330),'+ sua classe!',int(62*ke),fill=RED)
        kc=pop(45.88,t,0.2)
        if kc>0:T(d,(W//2,H-210),'Black Guild: quase 2.000!',int(50*kc),fill=GOLD)
        kh=pop(48.587,t,0.2)
        if kh>0:T(d,(W//2,H-130),'FAZ PARTE DA HISTORIA!',int(62*kh),fill=RED)
    buf=io.BytesIO();im.save(buf,format='JPEG',quality=88);ff.stdin.write(buf.getvalue())
    if fi%100==0:print(f'  frame {fi}/{N} t={t:.1f}s sc={sc}')

ff.stdin.close();ff.stderr.read();ff.wait()
print(f'Pronto: {outp}')
if os.path.exists(outp):print(f'  bytes: {os.path.getsize(outp):,}')
