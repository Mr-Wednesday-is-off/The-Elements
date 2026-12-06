# Writes the app icon as SVG. mode: "any" (rounded tile, transparent corners) or "maskable" (full-bleed, content in safe zone)
import sys, math
def svg(mode='any'):
    full = mode in ('maskable','apple')
    s = 0.74 if mode == 'maskable' else (0.9 if mode == 'apple' else 1.0)          # shrink artwork into the maskable safe zone
    cx = cy = 256
    def T(x): return cx + (x - cx) * s
    r_bg = 0 if full else 112
    orbits = [(0, '#22d3ee'), (60, '#f472b6'), (120, '#facc15')]
    rx, ry = 176*s, 62*s
    parts = []
    for ang, col in orbits:
        parts.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{col}" stroke-width="{13*s:.1f}" transform="rotate({ang} {cx} {cy})" filter="url(#g)" opacity=".95"/>')
    elec = []
    for k,(ang, col) in enumerate(orbits):
        t = [0.35, 2.4, 4.3][k]
        x, y = rx*math.cos(t), ry*math.sin(t)
        a = math.radians(ang); X = cx + x*math.cos(a) - y*math.sin(a); Y = cy + x*math.sin(a) + y*math.cos(a)
        elec.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{17*s:.1f}" fill="#fff" filter="url(#g2)"/><circle cx="{X:.1f}" cy="{Y:.1f}" r="{11*s:.1f}" fill="#fff"/>')
    nuc = []
    pts = [(0,0,'p'),(-26,-14,'n'),(24,-18,'p'),(-20,22,'p'),(22,20,'n'),(2,-32,'n'),(-34,6,'n'),(34,2,'p'),(0,30,'n')]
    for x,y,k in pts:
        col = '#ff5b4d' if k=='p' else '#a9b8dc'
        nuc.append(f'<circle cx="{cx+x*s:.1f}" cy="{cy+y*s:.1f}" r="{21*s:.1f}" fill="url(#{k})"/>')
    tile = '' if full else ''
    border = f'<rect x="{T(30):.1f}" y="{T(30):.1f}" width="{452*s:.1f}" height="{452*s:.1f}" rx="{(96 if not full else 90)*s:.1f}" fill="none" stroke="url(#edge)" stroke-width="{10*s:.1f}" opacity=".9"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512">
<defs>
<radialGradient id="bg" cx="50%" cy="42%" r="70%"><stop offset="0" stop-color="#16224d"/><stop offset=".55" stop-color="#0a1129"/><stop offset="1" stop-color="#04060b"/></radialGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8ab4ff"/><stop offset=".5" stop-color="#8b8cf8"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
<radialGradient id="p" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffb3a8"/><stop offset=".45" stop-color="#ff5b4d"/><stop offset="1" stop-color="#8a1d14"/></radialGradient>
<radialGradient id="n" cx="35%" cy="30%" r="75%"><stop offset="0" stop-color="#ffffff"/><stop offset=".45" stop-color="#a9b8dc"/><stop offset="1" stop-color="#3a4669"/></radialGradient>
<radialGradient id="halo" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#6d8dff" stop-opacity=".55"/><stop offset="1" stop-color="#6d8dff" stop-opacity="0"/></radialGradient>
<filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{7*s:.1f}" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="g2" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="{9*s:.1f}"/></filter>
</defs>
<rect width="512" height="512" rx="{r_bg}" fill="url(#bg)"/>
{border}
<circle cx="{cx}" cy="{cy}" r="{150*s:.1f}" fill="url(#halo)"/>
{''.join(parts)}
{''.join(nuc)}
{''.join(elec)}
</svg>'''
if __name__ == '__main__':
    open(sys.argv[2], 'w').write(svg(sys.argv[1]))
