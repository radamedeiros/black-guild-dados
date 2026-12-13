import json, os, sys, math, subprocess, random
sys.path.insert(0, '/mnt/project-files/vendas/jogo_piratas/video1')
import render as RM
from render import *

SP = '/mnt/project-files/vendas/jogo_piratas/sprites_piratas/'

def topband(im, h=470):
    g = Image.new('L', (1, h))
    g.putdata([int(170 * (1 - y / h) ** 0.8) for y in range(h)])
    g = g.resize((W, h))
    blk = Image.new('RGB', (W, h), (10, 6, 14))
    im.paste(blk, (0, 0), g)
    return im

_orig_rada = rada
def rada(im, pose, t, h=740, x=-40, ts=0):
    try: _orig_rada(im, pose, t, h, x, ts)
    except FileNotFoundError: pass

WJ = os.path.join(os.path.dirname(__file__), 'words4.json')
if os.path.exists(WJ):
    RM.words = [(w, s, e) for w, s, e in json.load(open(WJ))]
else:
    RM.words = []

# V4 scene boundaries (match ElevenLabs word timestamps)
B = {
    's2': 3.2,     # capitão desceu
    's3': 7.92,    # intro membros: saback
    's4': 16.08,   # 利維 destaque
    's5': 20.16,   # meta 21/50
    's6': 26.046,  # CTA EMBARCAR
    'end': 32.72,
    'saback': 7.92, 'pedro': 10.24, 'brayan': 12.72, 'levi': 16.08,
    'emb': 26.046,
}
DUR = B['end'] + 0.6

MEMBERS = [
    ('saback',  'Domador',     'PirataPistola', (100, 200,  50)),
    ('pedro',   'Espadachim',  'PirataEspada',  (220, 150,  50)),
    ('Brayan',  'Mago de Luz', 'PirataEspada',  (160,  90, 220)),
    ('利維',    'Monstro',     'PirataChapeu',  (200,  50, 200)),
]
MTIMES = [B['saback'], B['pedro'], B['brayan'], B['levi']]

_sp4 = {}
def pirata(name, t, scale=9):
    fr = int(t * 6) % 4
    k = (name, fr)
    if k not in _sp4:
        sh = Image.open(SP + name + '.png').convert('RGBA')
        f = sh.crop((fr * 32, 0, fr * 32 + 32, 32))
        _sp4[k] = f.resize((32 * scale, 32 * scale), Image.NEAREST)
    return _sp4[k]

GAME = os.environ.get('GAME_BG4', '/home/claude/v4rec/game_bg4.mp4')
_gv = {'p': None, 'i': -1, 'im': None}
def island_bg(t):
    GF = 30; i = int(round(t * GF))
    if _gv['p'] is None or i < _gv['i']:
        if _gv['p']: _gv['p'].kill()
        _gv['p'] = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{i / GF:.4f}', '-i', GAME, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        _gv['i'] = i - 1
    while _gv['i'] < i:
        buf = _gv['p'].stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        _gv['im'] = Image.frombytes('RGB', (W, H), buf); _gv['i'] += 1
    return _gv['im'].copy()

def tag4(im, cx, y, name, func, col):
    try:
        from PIL import ImageFont
        font_cjk = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', 42)
    except Exception:
        font_cjk = None
    d = ImageDraw.Draw(im)
    txt = f'{name}  ·  {func}'
    # measure with CJK font if name has CJK chars
    has_cjk = any('一' <= c <= '鿿' for c in name)
    fnt = font_cjk if (has_cjk and font_cjk) else F(42)
    w = d.textlength(txt, font=fnt) + 60
    d.rounded_rectangle((cx - w / 2, y, cx + w / 2, y + 72), 16,
                         fill=(25, 18, 22), outline=col, width=5)
    d.text((cx - w / 2 + 30, y + 14), txt, font=fnt, fill=WHITE)
    d.polygon([(cx - 18, y + 72), (cx + 18, y + 72), (cx, y + 100)], fill=col)

def prog_bar4(im, t, frac, label, y=1150):
    panel(im, (60, y, 1020, y + 190))
    d = ImageDraw.Draw(im)
    T(d, (W // 2, y + 42), 'VILA DE PESCADORES', 48, GOLD)
    bar(im, 110, y + 90, 840, 76, frac, label)

def frame(t):
    # SCENE 1: GANCHO [0 – 3.2s] ─ "VINTE E UM PIRATAS!"
    if t < B['s2']:
        im = island_bg(t)
        im = vignette(im, 0.4)
        im = shake(im, t, 0.05, 0.3, 24)
        k1 = pop(0.07, t, 0.12)
        if k1:
            d = ImageDraw.Draw(im)
            T(d, (W // 2, 320), 'VINTE E UM', int(140 * k1), GOLD)
            T(d, (W // 2, 490), 'PIRATAS!', int(170 * k1), RED)
        text_pop(im, (W // 2, 720), '12 na tripulação', 60, 1.6, t)
        rada(im, 'comemorando', t, 720, -40)
        im = flash(im, t, 0.07)

    # SCENE 2: CAPITÃO DESCEU [3.2 – 7.92s]
    elif t < B['s3']:
        im = island_bg(t)
        im = vignette(im, 0.35)
        text_pop(im, (W // 2, 300), 'O Capitão desceu', 68, B['s2'] + 0.3, t)
        text_pop(im, (W // 2, 410), 'do navio...', 68, B['s2'] + 1.2, t)
        text_pop(im, (W // 2, 580), 'para o ACAMPAMENTO!', 72, B['s2'] + 2.0, t, GOLD)
        rada(im, 'bracos', t, 720, -40, B['s2'])

    # SCENE 3: MEMBER INTROS [7.92 – 16.08s] ─ saback, pedro, brayan
    elif t < B['s4']:
        im = island_bg(t)
        im = topband(im)
        active = -1
        for i, mt in enumerate(MTIMES[:3]):  # only first 3 in this scene
            if t >= mt: active = i
        if active >= 0:
            nm, func, sprite_name, col = MEMBERS[active]
            t0 = MTIMES[active]
            sp = pirata(sprite_name, t, scale=10)
            k = pop(t0, t, 0.22)
            hh = int(sp.height * k)
            if hh > 4:
                sp2 = sp.resize((int(sp.width * hh / sp.height), hh), Image.NEAREST)
                im.paste(sp2, (W // 2 - sp2.width // 2, 900 - hh), sp2)
            if k >= 0.8:
                tag4(im, W // 2, 940, nm, func, col)
            text_pop(im, (W // 2, 300), nm.upper() + '!', 110, t0, t, col)
            art = 'o '
            text_pop(im, (W // 2, 440), art + func + '!', 70, t0 + 0.3, t)
        rada(im, 'apontando', t, 680, -50, B['s3'])

    # SCENE 4: 利維 DESTAQUE [16.08 – 20.16s]
    elif t < B['s5']:
        im = island_bg(t)
        im = vignette(im, 0.5)
        nm, func, sprite_name, col = MEMBERS[3]
        sp = pirata(sprite_name, t, scale=14)
        k = pop(B['levi'], t, 0.25)
        hh = int(sp.height * k)
        if hh > 4:
            sp2 = sp.resize((int(sp.width * hh / sp.height), hh), Image.NEAREST)
            im.paste(sp2, (W // 2 - sp2.width // 2, 950 - hh), sp2)
        if k >= 0.5:
            tag4(im, W // 2, 980, nm, func, col)
        # Japanese characters dramatic reveal
        t0l = B['levi']
        kl = pop(t0l, t, 0.3)
        if kl:
            d = ImageDraw.Draw(im)
            try:
                from PIL import ImageFont
                fnt_jp = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc', int(220 * kl))
            except Exception:
                fnt_jp = F(int(180 * kl))
            d.text((W // 2 - 110, 200), '利維', font=fnt_jp, fill=col)
        text_pop(im, (W // 2, 500), 'O MONSTRO!', 90, B['levi'] + 0.5, t, col)
        text_pop(im, (W // 2, 620), 'vindo do Japão!', 60, B['levi'] + 1.5, t)
        rada(im, 'comemorando', t, 680, -40, B['s4'])

    # SCENE 5: META 21/50 [20.16 – 26.046s]
    elif t < B['s6']:
        tl = t - B['s5']
        im = island_bg(t)
        im = vignette(im, 0.4)
        text_pop(im, (W // 2, 280), 'A ilha tem', 68, B['s5'], t)
        k_num = pop(B['s5'] + 0.5, t, 0.3)
        if k_num:
            d = ImageDraw.Draw(im)
            T(d, (W // 2, 440), '21 seguidores!', int(100 * k_num), GOLD)
        fill = min(0.42, 0.42 * pop(B['s5'] + 1.0, t, 2.0))
        prog_bar4(im, t, fill, '21 / 50', y=600)
        text_pop(im, (W // 2, 850), 'faltam 29 pra Vila de Pescadores!', 54, B['s5'] + 2.5, t, RED)
        rada(im, 'bracos', t, 680, -40, B['s5'])

    # SCENE 6: CTA [26.046s – end]
    else:
        tl = t - B['s6']
        im = island_bg(t)
        im = vignette(im, 0.4)
        text_pop(im, (W // 2, 260), 'quer entrar na tripulação?', 60, B['s6'], t)
        text_pop(im, (W // 2, 370), 'segue @westguild', 68, B['s6'] + 1.5, t, GOLD)
        k = pop(B['emb'], t)
        if k:
            pul = 1 + 0.05 * math.sin(t * 10)
            s = k * pul
            d = ImageDraw.Draw(im)
            bw, bh = int(820 * s), int(140 * s)
            cx2, cy = W // 2, 650
            d.rounded_rectangle((cx2 - bw // 2, cy - bh // 2, cx2 + bw // 2, cy + bh // 2),
                                 32, fill=RED, outline=WHITE, width=7)
            T(d, (cx2, cy), 'Comenta EMBARCAR!', int(68 * s))
            text_pop(im, (W // 2, 790), '+ sua função', 58, B['emb'] + 0.4, t, GOLD)
        text_pop(im, (W // 2, 1350), 'A aventura começa agora!', 62, 30.5, t, RED)
        rada(im, 'comemorando', t, 700, -40, B['s6'])
        im = flash(im, t, B['s6'], 0.1)

    return im


if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        os.makedirs('/tmp/v4', exist_ok=True)
        for ts in sys.argv[2:]:
            frame(float(ts)).save(f'/tmp/v4/s4_{ts}.png')
            print(f'saved s4_{ts}.png')
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(
        ['ffmpeg', '-y', '-v', 'error',
         '-f', 'rawvideo', '-pix_fmt', 'rgb24',
         '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '20',
         '-pix_fmt', 'yuv420p', out],
        stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(frame(i / FPS).convert('RGB').tobytes())
    p.stdin.close()
    p.wait()
    print('done')
