"""Draws the two page backgrounds. Run: python art.py   (needs Microsoft Edge)"""
import random, subprocess, sys
from pathlib import Path
H = Path(__file__).parent
RED, DEEP, YEL, INK, CREAM, KRAFT = "#DA291C", "#9E1510", "#FFC72C", "#27251F", "#FFF4DC", "#D9A864"
ARCH = '<path d="m195.8 17.933c23.3 0 42.2 98.3 42.2 219.7h34c0-130.7-34.3-236.5-76.3-236.5-24 0-45.2 31.7-59.2 81.5-14-49.8-35.2-81.5-59-81.5-42 0-76.2 105.7-76.2 236.4h34c0-121.4 18.7-219.6 42-219.6s42.2 90.8 42.2 202.8h33.8c0-112 19-202.8 42.3-202.8"/>'
arch = lambda x, y, w, c: f'<g transform="translate({x} {y}) scale({w/272.7})" fill="{c}">{ARCH}</g>'
def text(x, y, s, size, c, font="Bowlby", rot=0, anchor="start"):
    lines = "".join(f'<tspan x="{x}" dy="{0 if i == 0 else size*(1.02 if font=="Bowlby" else .98)}">{t}</tspan>' for i, t in enumerate(s.split("|")))
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{c}" text-anchor="{anchor}" transform="rotate({rot} {x} {y})">{lines}</text>'
def arrow(d, c, tip):
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round"/><path d="{tip}" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
def fry(x, y, l, r, w=26):
    return f'<g transform="translate({x} {y}) rotate({r})"><rect x="4" y="6" width="{l}" height="{w}" fill="#000" opacity=".22"/><rect width="{l}" height="{w}" rx="3" fill="{YEL}"/><rect y="{w*.68}" width="{l}" height="{w*.32}" fill="#E8A317"/></g>'
def torn(x1, x2, y, step=14, amp=9, seed=1):
    r = random.Random(seed); return " ".join(f"L{x} {y+(amp if i%2 else 0)+r.uniform(-2,2):.0f}" for i, x in enumerate(range(x2, x1 - 1, -step)))
def salt(n, x1, y1, x2, y2, seed):
    r = random.Random(seed); return "".join(f'<rect x="{r.uniform(x1,x2):.0f}" y="{r.uniform(y1,y2):.0f}" width="{r.choice([3,4,5])}" height="{r.choice([3,4])}" fill="#fff" opacity=".8" transform="rotate({r.uniform(0,40):.0f} {x1} {y1})"/>' for _ in range(n))

# ---------- page 1: the fries box ----------
L, R, TOP = 760, 1870, 720
stripes = "".join(f'<path d="M{x} {TOP+150} L{x+34} {TOP+150} L{(x+34-1315)*.9+1315:.0f} 1090 L{(x-1315)*.9+1315:.0f} 1090Z" fill="{RED}"/>' for x in range(L + 40, R - 40, 68))
one = f'''<rect width="1920" height="1080" fill="{RED}"/>
<g opacity=".5">{"".join(f'<circle cx="{x+(y//26%2)*13}" cy="{y}" r="{max(0,(y-560)/85):.1f}" fill="#C31F14"/>' for y in range(570,1090,26) for x in range(0,760,26))}</g>
<g filter="url(#cut)">
 <path d="M{L-34} {TOP-6} C{L+60} {TOP-120} {L+180} {TOP-190} 1315 {TOP-200} S{R-60} {TOP-120} {R+30} {TOP-6}Z" fill="{DEEP}"/>
</g>
<g filter="url(#cut)">
 <path d="M{L-26} {TOP+12} L{R+42} {TOP+12} L{R-50} 1100 L{L+70} 1100Z" fill="#000" opacity=".25"/>
 <path d="M{L-34} {TOP} L{R+30} {TOP} L{R-62} 1100 L{L+58} 1100Z" fill="{CREAM}"/>
 <g clip-path="url(#box)">{stripes}</g>
 <circle cx="1315" cy="984" r="92" fill="{RED}"/><circle cx="1315" cy="984" r="92" fill="none" stroke="{CREAM}" stroke-width="10"/>
</g>
{arch(1258, 932, 114, YEL)}
<g filter="url(#cut)">{fry(560,1010,210,-14)}{fry(640,1052,170,9)}</g>{salt(26,520,960,760,1070,4)}
{arch(64, 44, 118, YEL)}
{text(60, 236, "What goes|wrong at|McDonald's?", 86, CREAM)}
<g filter="url(#cut)"><path d="M58 640 L640 622 L652 914 L574 926 L70 930Z" fill="#000" opacity=".22"/><path d="M50 630 L632 612 L644 902 L62 920Z" fill="#fff"/><path d="M50 630 L632 612 L633 640 L51 658Z" fill="{YEL}"/></g>
{text(92, 884, "a real review. click a fry to change it", 32, RED, "Marker", -1.5)}
{text(1420, 170, "The ice cream machine joke?|About 1 in 100 unhappy|reviews mention it.", 44, CREAM, "Marker", -2)}
{arrow("M1716 312 C1752 390 1764 480 1752 600", CREAM, "M1734 578 L1751 604 L1774 582")}
{text(1106, 232, "The angriest.|88% of these|gave one star.", 44, YEL, "Marker", 3)}
{arrow("M1112 346 C1106 372 1092 392 1064 402", YEL, "M1084 380 L1061 403 L1091 412")}'''

# ---------- page 2: the receipt and the bags ----------
def bag(x, y, w, h, seed, tilt):
    r = random.Random(seed); top = " ".join(f"L{x+w*i/12:.0f} {y+(9 if i%2 else 0)}" for i in range(13))
    return f'''<g transform="rotate({tilt} {x+w/2} {y+h})"><g filter="url(#cut)"><path d="M{x+12} {y+14} h{w} v{h} h-{w}Z" fill="#000" opacity=".2"/><path d="M{x} {y} {top} L{x+w-4} {y+h} L{x+4} {y+h}Z" fill="{KRAFT}"/>
<path d="M{x+w*.86} {y+8} L{x+w} {y+8} L{x+w-4} {y+h} L{x+w*.86} {y+h}Z" fill="#C08F4C"/><path d="M{x+14} {y+h*.8} L{x+w*.84} {y+h*.78}" stroke="#C08F4C" stroke-width="3"/></g></g>'''
two = f'''<rect width="1920" height="1080" fill="{YEL}"/>
<g fill="#F5B50F">{"".join(f'<path d="M{x} 0 h60 l-260 1080 h-60Z"/>' for x in range(740,2300,150))}</g>
<g filter="url(#cut)"><path d="M74 -10 L634 -10 L640 1052 {torn(76,640,1052,seed=3)}Z" fill="#000" opacity=".2"/><path d="M60 -10 L620 -10 L624 1040 {torn(60,624,1040,seed=3)}Z" fill="#fff"/></g>
{arch(300, 22, 78, YEL)}
{text(340, 122, "36 RESTAURANTS, BEST TO WORST", 21, INK, "Mono", 0, "middle")}
<path d="M86 136 H596" stroke="{INK}" stroke-width="2" stroke-dasharray="7 6"/>
{text(342, 1016, "THANK YOU. COME AGAIN?", 21, INK, "Mono", 0, "middle")}
{text(700, 112, "Same menu. Same corner|of New York.", 66, INK)}
{bag(716,300,330,300,1,-1.2)}{bag(1110,288,330,312,2,.8)}{bag(1500,304,330,296,3,1.6)}
{text(1078, 268, "300 metres", 38, RED, "Marker", -3, "middle")}{text(1470, 262, "130 metres!", 38, RED, "Marker", 3, "middle")}
<path d="M1010 290 C1050 276 1100 276 1146 288 M1400 286 C1440 272 1500 274 1540 292" fill="none" stroke="{RED}" stroke-width="5" stroke-dasharray="4 13" stroke-linecap="round"/>
<g filter="url(#cut)"><path d="M708 652 L1408 664 L1400 1010 L702 1004Z" fill="#000" opacity=".2"/><path d="M696 640 L1396 652 L1388 998 L690 992Z" fill="{CREAM}"/></g>
<g filter="url(#cut)"><path d="M1452 664 L1862 652 L1872 1004 L1462 1010Z" fill="#000" opacity=".2"/><path d="M1440 652 L1850 640 L1860 992 L1450 998Z" fill="{RED}"/></g>
{text(1474, 712, "What I'd fix, in order", 44, CREAM, "Marker", -1.5)}'''

def draw(name, body):
    html = f'''<style>@font-face{{font-family:Bowlby;src:url(BowlbyOne-Regular.ttf)}}@font-face{{font-family:Marker;src:url(CoveredByYourGrace.ttf)}}@font-face{{font-family:Mono;src:local("Consolas Bold")}}*{{margin:0}}body{{width:1920px;height:1080px;overflow:hidden}}</style>
<svg width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg"><defs>
<filter id="cut" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="7" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="9" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="2" seed="2"/><feColorMatrix values="0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 .5 -.19"/></filter>
<clipPath id="box"><path d="M{L-34} {TOP} L{R+30} {TOP} L{R-62} 1100 L{L+58} 1100Z"/></clipPath></defs>
{body}<rect width="1920" height="1080" filter="url(#grain)" opacity=".3"/></svg>'''
    (H / f"{name}.html").write_text(html, encoding="utf-8")
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", f"--user-data-dir={sys.argv[1] if len(sys.argv)>1 else H/'edge'}-{name}", "--hide-scrollbars",
                    "--force-device-scale-factor=1.5", "--window-size=1920,1080", "--virtual-time-budget=4000", f"--screenshot={H/name}.png", (H / f"{name}.html").as_uri()], timeout=50, capture_output=True)
    from PIL import Image
    Image.open(H / f"{name}.png").convert("RGB").save(H / f"{name}.jpg", quality=90); (H / f"{name}.png").unlink()
if __name__ == "__main__":
    draw("fries", one); draw("receipt", two)
