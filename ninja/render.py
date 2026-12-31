"""Build one self-contained, script-free animated SVG for GitHub's image renderer."""
from datetime import timedelta
from math import atan2, ceil, cos, degrees, hypot, sin
from pathlib import Path
from string import Template
import xml.etree.ElementTree as ET

from calendar_data import fetch
from landscape import details, use

HERE = Path(__file__).resolve().parent
PAPER = HERE.parent / 'assets' / 'ninja.svg'
COLORS = ('#192a43','#128350','#17ac60','#2ad679','#65fa9a')
HOME = 403
FLOOR = 178


def chart(total, days):
    first, last = min(days), max(days)
    sunday = first - timedelta(days=(first.weekday()+1)%7)
    columns = (last - sunday).days // 7 + 1
    pitch = 1005 / (columns-1)
    stats = f'{total:,} contribution{"s" if total != 1 else ""}'
    parts, targets = [], []
    for d, level in sorted(days.items()):
        col, row = divmod((d-sunday).days, 7)
        x, y = round(74 + pitch*col, 2), 272 + row*19
        if d.day == 1 and col < columns-1:
            parts.append(f'<text x="{x-7}" y="252">{d:%b}</text>')
        if level:
            targets.append((d,x,y))
        parts.append(f'<rect x="{round(x-7.5,2)}" y="{y-7.5}" width="15" height="15" rx="3" fill="{COLORS[level]}" data-date="{d}" data-level="{level}"/>')
    for row, name in [(1,'Mon'), (3,'Wed'), (5,'Fri')]:
        parts.append(f'<text x="54" y="{277+19*row}" text-anchor="end">{name}</text>')
    n = len(targets)
    active = f'{n} active day{"s" if n != 1 else ""}'
    parts.append(use('blade',38,422,.68,15))
    parts.append(f'<text class="stat" x="60" y="428"><tspan class="n">{stats}</tspan>'
                 f'<tspan dx="9" fill="#6a89ae">·</tspan><tspan dx="9">{active}</tspan></text>')
    parts.append('<text x="928" y="427" text-anchor="end">Less</text><text x="1050" y="427">More</text>')
    for i, color in enumerate(COLORS):
        parts.append(f'<rect x="{940+i*21}" y="414" width="15" height="15" rx="3" fill="{color}"/>')
    summary = (f'{stats} across {active} from {first} to {last}. '
               'A ninja leaps across a moonlit roof, throwing a star at each green day.')
    return '\n'.join(parts), targets, summary


def number(value):
    return str(round(value, 6)) if isinstance(value,float) else str(value)


def track(duration, prop, points, discrete=False):
    """Make an absolute-time track. Extend first and last poses to both loop boundaries."""
    keys = dict(points)
    keys.setdefault(0, keys[min(keys)])
    keys.setdefault(duration, keys[max(keys)])
    times = sorted(keys)
    timestr = ';'.join(number(t/duration) for t in times)
    values = ';'.join(number(keys[t]) for t in times)
    kind = 'animate attributeName="opacity"' if prop == 'opacity' else f'animateTransform attributeName="transform" type="{prop}"'
    mode = ' calcMode="discrete"' if discrete else ''
    return f'<{kind} values="{values}" keyTimes="{timestr}" dur="{duration}s"{mode} repeatCount="indefinite"/>'


def figure(moves=None):
    def joint(name, art, prop='rotate'):
        if not moves:
            return art
        return f'<g>{moves(name,prop)}{art}</g>'
    arm = joint('arm',use('arm',0,0)) if moves else use('arm',0,0,1,38)
    body = (use('streamers' if moves else 'silk-still',0,0)+use('katana',0,0)
            + joint('rear',use('rear-arm',0,0)) + use('tunic',0,0)
            + f'<g transform="translate(7 -20)">{arm}</g>' + use('mask',0,0))
    legs = joint('back',use('left-leg',0,0))+joint('front',use('right-leg',0,0))
    return joint('position',joint('facing',legs+joint('lean',body),'scale'),'translate')


def strike(duration, day, start, origin, target):
    x0, y0 = origin
    x, y = target
    dist = hypot(x-x0,y-y0)
    angle = degrees(atan2(y-y0,x-x0))
    end = start + .33 + dist/1250
    restore = duration - 1.15 + .64*x/1120

    def tween(prop,*points):
        return track(duration,prop,points)

    def show(a,b,fade=.04):
        return tween('opacity',(a,0),(a+.036,1),(b,1),(b+fade,0))

    return (f'<g data-target="{day}">'
            f'<g transform="translate({x} {y})">'
            '<g opacity="0">'+show(start-.16,end-.06)+use('aim',0,0)+'</g>'
            '<g opacity="0">'+show(end-.035,restore,.24)+
            '<rect x="-7.6" y="-7.6" width="15.2" height="15.2" rx="3" fill="#192a43"/>'
            '<path d="M-2.5 0L0 -2.5 2.5 0 0 2.5Z" fill="#4c9abc"/></g>'
            '<g opacity="0">'+show(end-.046,end+.04,.29)
            +tween('scale',(end-.04,.3),(end+.095,.9),(end+.33,1.46))+use('hit',0,0)+'</g></g>'
            f'<g transform="translate({x0:.2f} {y0:.2f}) rotate({angle:.3f})">'
            '<g opacity="0">'+show(start,end,.022)
            +tween('translate',(start,'0 0'),(end,f'{dist:.2f} 0'))
            +'<g>'+tween('scale',(start,.24),(start+.12,1),(end-.08,1),(end,.51))
            +use('shot',0,0)+'</g></g></g></g>')


def performance(targets):
    # Partition into volleys. Every active date is used exactly once, even in a full year.
    n = len(targets)
    count = min(ceil(n/3), 10 + max(0, ceil((n-30)/6)))
    volleys = [targets[i*n//count:(i+1)*n//count] for i in range(count)]
    if count >= 3:
        # Fire at the oldest square while jumping back from the far right.
        volleys[0][0], volleys[2][0] = volleys[2][0], volleys[0][0]
    stops = [563, 1025, 965, 300, 695, 145, 520, 898, 420, 185]
    flight, beat = 1.19, 1.56
    duration = round(2.85 + beat * (count+1), 2)
    keys = {'position':{0:f'{HOME} {FLOOR}'}, 'facing':{0:'1 1'}, 'arm':{0:38},
            'lean':{0:0},'back':{0:0},'front':{0:0},'rear':{0:0}}
    shots = []
    a = HOME
    for i, volley in enumerate(volleys + [[]]):
        if not n:
            break
        b = stops[i%len(stops)] if volley else HOME
        h = [89,78,95,74,90,82][i%6]
        t0 = .67+i*beat
        right = sum(x for _,x,_ in volley) >= len(volley)*(a+b)/2 if volley else b>a
        face = 1 if right else -1
        keys['facing'][t0-.12] = f'{face} 1'

        def point(u):
            return a+(b-a)*u, FLOOR-4*h*u*(1-u)

        # The path and release point use the very same parabolic clock.
        times = [.5 + (j-(len(volley)-1)/2)*min(.132,.62/max(1,len(volley)-1))
                 for j in range(len(volley))]
        for u in sorted(set([j/16 for j in range(17)]+times)):
            px,py = point(u)
            keys['position'][t0+flight*u] = f'{px:.2f} {py:.2f}'
        for phase, lean, back, front, rear, arm in [
                (-.22,0,0,0,0,38),(-.07,13,-6,5,-15,61),(0,9,0,0,0,40),
                (.14,-7,-21,9,21,-25),(.42,0,14,-43,18,-42),
                (.65,0,20,-36,24,10),(.88,10,-12,-15,-8,27),
                (1,2,0,0,0,38),(1.06,13,0,0,-8,52),(1.13,0,0,0,0,38)]:
            moment = t0+flight*phase
            for key, value in [('lean',lean),('front',front),('back',back),('rear',rear),('arm',arm)]:
                if volley and .14 < phase < .88 and key == 'arm':
                    continue
                keys[key][moment] = value
        if volley:
            # Hold the torso steady over the center of the jump for accurate throws.
            for u in (.17,.83):
                keys['lean'][t0+flight*u] = 0
        else:
            for phase, rot in [(.14,0),(.34,75),(.5,177),(.70,300),(.88,360),(1,360),(1.06,372),(1.13,360)]:
                keys['lean'][t0+flight*phase] = rot
                keys['front'][t0+flight*phase] = rot+(-46 if .2<phase<.8 else 0)
                keys['back'][t0+flight*phase] = rot+(32 if .2<phase<.8 else 0)
            for u in (.42,.65):
                for k in ('lean','front','back'):
                    keys[k].pop(t0+flight*u)
        for u,(day,x,y) in zip(times,volley):
            start = t0+flight*u
            px,py = point(u)
            shoulder = px+7*face, py-20
            angle = atan2(y-shoulder[1],(x-shoulder[0])*face)
            keys['arm'][start-.092] = round(degrees(angle)-62,1)
            keys['arm'][start] = round(degrees(angle)+6,1)
            origin = shoulder[0]+47*cos(angle)*face, shoulder[1]+47*sin(angle)
            shots.append(strike(duration,day,start,origin,(x,y)))
        a = b
    keys['facing'][duration-.84]='1 1'

    def moves(key, prop):
        return track(duration,prop,keys[key].items(),key=='facing')

    still = f'<g class="still" transform="translate({HOME} {FLOOR})">'+figure()+'</g>'
    art = f'<g class="motion">{figure(moves)}{"".join(shots)}</g>'
    return still+art, duration


def render(total, days):
    grid, targets, summary = chart(total,days)
    animation, duration = performance(targets)
    template = Template((HERE/'scene.svg').read_text(encoding='utf-8'))
    svg = template.substitute(**details(), actor=(HERE/'actor.svg').read_text(encoding='utf-8'),
                              summary=summary, calendar=grid, animation=animation)
    ET.fromstring(svg)
    return svg, duration


if __name__ == '__main__':
    total, days = fetch()
    svg, duration = render(total, days)
    PAPER.parent.mkdir(exist_ok=True)
    PAPER.write_text(svg, encoding='utf-8')
    print(f'{total} contributions, {sum(bool(d) for d in days.values())} active days, {duration}s loop')
