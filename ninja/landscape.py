"""Decorative layers, drawn from fixed seeds so only the calendar needs to change."""
from random import Random


def use(symbol, x, y, scale=1, angle=0):
    transform = f'translate({x} {y})'
    if angle:
        transform += f' rotate({angle})'
    if scale != 1:
        transform += f' scale({scale})'
    return f'<use xlink:href="#{symbol}" transform="{transform}"/>'


def boughs(r):
    out = ['''<path fill="#080c26" d="M0 166L28 119 67 92 103 46 159 31 192 7 261 0 240 0 190 3 163 21 117 29 147 0H136L93 33 61 47 43 0H31L38 56 0 91Z"/>
    <path fill="#1a2048" d="M0 135L23 107 63 79 92 47 49 82 16 94 40 63 81 42 35 59 0 85Z"/>
    <path stroke="#070d2e" fill="none" stroke-width="4" d="M43 114L104 94 156 49 217 46 260 23M93 47L130 61 191 44M12 145L75 136 99 110M32 69L15 26 10 0M160 25L212 16 233 0M1120 62L1085 48 1061 17 980 0M1120 5L1033 25 998 20 967 40"/>
    <path fill="#080e2c" d="M1120 84L1081 29 1045 24 991 0H1014L1062 12 1081 18 1099 0H1120Z"/>''']
    for x, y, size in [(29,10,55),(72,32,40),(99,4,54),(149,11,37),(175,37,26),
                       (233,21,28),(278,5,26),(95,88,20),(9,119,37),(75,130,18),
                       (1107,18,52),(1062,39,27),(1005,12,31),(967,36,15),(936,0,28)]:
        for layer, color in enumerate(['#22143e','#51205c','#922463','#ff6193','#ffb5c7']):
            for _ in range(5 if layer < 3 else 4):
                xx, yy = x+r.randint(-size,size), y+r.randint(-size//2,size//2)
                s = round(size * (1.54-.35*layer) * r.uniform(.35,.7), 1)
                if layer < 3:
                    out.append(f'<g color="{color}">'+use('blossoms',xx,yy,round(s/35,2),r.randrange(-30,30))+'</g>')
                else:
                    out.append(f'<g color="{color}">'+use("sakura",xx,yy,round(r.uniform(.22,.89),2),r.randrange(72))+'</g>')
    return ''.join(out)


def details():
    r = Random(721)
    stars, craters, village, trees, petals = [], [], [], [], []
    for i in range(127):
        x, y = r.randrange(1120), r.randrange(157)
        stars.append(use('glint',x,y,round(r.uniform(.3,.8),2)) if i % 10 == 0 else
                     f'<circle cx="{x}" cy="{y}" r="{r.choice([.6,.9,1.2])}" fill="#b7e5ff" opacity=".{r.randrange(3,9)}"/>')
    for _ in range(48):
        x, y, rad = r.randint(-80,80), r.randint(-80,80), r.randrange(2,15)
        if (x*x+y*y)**.5+rad < 86:
            craters.append(f'<circle cx="{403+x}" cy="{113+y}" r="{rad}" fill="#49bfff" opacity=".095"/>')
    for x in range(8,1120,56):
        y = r.randrange(177,212)
        village.append(f'<path d="M{x-20} {y}h40v46h-40Z" fill="#112153"/>')
        village.append(use('eave', x, y, .43))
        village.append(f'<path d="M{x-13} {y+10}h27" stroke="#ffad83" stroke-width="3" stroke-dasharray="3 5"/>')
    for base, color, size in [(192,'#11204c',.53),(209,'#080f2b',.86)]:
        trees.append(f'<g color="{color}">')
        for x in range(0,1140,8):
            height = 2.5 if x<112 or x>1020 else (1.45 if 733<x<850 or 248<x<301 else .37)
            trees.append(use('fir',x+r.randint(-6,6),base+r.randrange(-4,7),round(size*r.uniform(.26,1.23)*height,2)))
        trees.append('</g>')
    for i in range(21):
        x,y = r.randrange(-122,1080), r.randrange(22,183)
        sec = r.randint(6,14)
        delay = r.randint(0,sec)
        petals.append(f'<g class="motion" color="{r.choice(["#ff83ac","#ffbddd","#ff6e9d"])}">'
                      f'<animateTransform attributeName="transform" type="translate" values="{x} {y};{x+91} {y+33};{x+168} {y+18};{x+253} {y+65}" dur="{sec}s" begin="-{delay}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values="0;.94;.82;0" dur="{sec}s" repeatCount="indefinite" begin="-{delay}s"/>'
                      +use('petal',0,0,round(r.uniform(.39,.94),2),r.randrange(-58,55))+'</g>')
    return dict(stars=''.join(stars), craters=''.join(craters), village=''.join(village),
                trees=''.join(trees), branches=boughs(r), petals=''.join(petals),
                tiles=''.join(use('tile',x,212) for x in range(0,1130,28)))
