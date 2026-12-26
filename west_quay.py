"""Generate the plan and rectilinear camera overlays from the West Quay dimensions."""
from pathlib import Path
import json

def plan(data, i):
    wings=data['wings']
    b=wings['B'][0][2]
    d=wings['D'][0][0]
    distance=5-wings['B'][0][1]
    out=[f'''<svg class="um-map" xmlns="http://www.w3.org/2000/svg" viewBox="-98 -69 196 161" role="img" aria-label="Plan with north at the top. The sightline from S1 passes between B and D through a {d-b} metre opening.">
    <defs>
      <pattern id="water{i}" width="3" height="3" patternTransform="rotate(32)" patternUnits="userSpaceOnUse"><path d="M0 0V3" stroke="#7195a1" stroke-width=".58"/></pattern>
      <pattern id="edge{i}" width="2.2" height="2.2" patternTransform="rotate(-45)" patternUnits="userSpaceOnUse"><path d="M0 0V2.2" stroke="#66635e" stroke-width=".43"/></pattern>
    </defs>
    <path d="M-98 66H98V92H-98Z" fill="url(#water{i})"/>
    <path d="M-98 66H98" fill="none" stroke="#aac4ca" stroke-width=".8"/>
    <path fill="#292b2a" d="M-82 -60H82V60H-82Z"/>
    <g fill="none" stroke="#656767" stroke-width=".42">
      <path d="M-98 -4H98M-98 4H98M-86 -68V-4M-86 4V60M86 -68V-4M86 4V60M-98 50H98M-98 60H98"/>
      <path d="M-82 -60H82V60H-82Z" stroke="#a19d93" stroke-dasharray="2 1.8"/>
      <path d="M-98 0H98M0 -68V66" stroke-dasharray="3 2"/>
    </g>
    <path fill="url(#edge{i})" d="M-98 -55H-91V-9H-98ZM91 -55H98V-9H91ZM-98 9H-91V46H-98ZM91 9H98V46H91Z"/>
    <path d="M-31 66h2v11h-2z M21 66h2v11h-2z M-36 76h15v3h-15z M16 76h15v3h-15z M-14 66h26v5h-26z" fill="#bbbaaf" stroke="#171817" stroke-width=".55"/>''']
    for x,y in [(-43,-25),(-39,21),(43,-25),(39,35)]:
        out.append(f'<path d="M{x-12} {y-9}h24v18h-24z" fill="#363b36" stroke="#555854" stroke-width=".48"/>')
        for s in (-8,0,8):
            for t in (-5.4,0,5.4):
                out.append(f'<circle cx="{x+s}" cy="{y+t}" r="2" fill="#626b5b" stroke="#292b2a" stroke-width=".36"/>')
    for x in range(-78,79,6):
        if abs(x)>=15:out.append(f'<circle cx="{x}" cy="55" r="1.85" fill="#888d75"/>')
    for key,parts in wings.items():
        for j,(x,y,X,Y,n) in enumerate(parts):
            w,h=X-x,Y-y
            fill=('#ed996c' if key=='B' else ('#e1dfd4' if n>=7 else '#bdbeb7'))
            out.append(f'<rect x="{x}" y="{-Y}" width="{w}" height="{h}" fill="{fill}" stroke="#161616" stroke-width=".36"/>')
            if not j:out.append(f'<text x="{(x+X)/2}" y="{-(y+Y)/2+3.1}" text-anchor="middle" fill="#141414" font-size="8.6" font-family="Arial,sans-serif">{key}</text>')
    out.append(f'''<path d="M0 -5L{b*71/distance:.3f} 66H{d*71/distance:.3f}Z" fill="#9adcf0" fill-opacity=".29" stroke="#b3dcea" stroke-width=".75"/>
    <circle cx="0" cy="-5" r="2" stroke="#242424" stroke-width=".6" fill="#e1f3fc"/>
    <text x="0" y="-11" fill="#d2e8ee" font-family="Arial,sans-serif" font-size="7" text-anchor="middle">S1</text>
    <path d="M{b} 49v9M{d} 49v9 M{b} 54H{d}" stroke="#fafafa" stroke-width=".7" fill="none"/>
    <path d="M-77 -54v11m-2 -8 2 -4 2 4 M46 85h30m-30 -2v4m15 -4v4m15 -4v4" fill="none" stroke="#eee" stroke-width=".72"/>
    <g fill="#e9e9e3" font-family="Arial,sans-serif" font-size="5.6"><text x="-79" y="-36">N</text><text x="79" y="87">30 m</text></g></svg>''')
    return ''.join(out)

def overlay(data):
    # S1 is 5 m north of the origin, at z = 1.65. 36 mm sensor and 27 mm lens.
    widths = data['wings']
    def p(x,y,z):
        f=1536*27/36/(5-y)
        return (768-x*f,512+1536*.102-(z-1.65)*f)
    def line(*points):
        return 'M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in points)
    west=widths['B'][0][2]
    east=widths['D'][0][0]
    x=p(east,-48,0)[0]
    X=p(west,-48,0)[0]
    right=p(west,-17,0)[0]
    at=p(west,-34,17)
    top_x=768+(at[0]-768)*(17-1.65)/(13.6-1.65)
    path=' '.join([
        line(p(east,-7,0),p(east,-48,0),p(east,-48,17),p(east,-7,17)),
        line(p(east,-7,0),p(east,-7,17)),
        line(p(west,-48,0),p(west,-48,17),at,(top_x,at[1])),
        line(p(west,-17,13.6),(top_x,at[1])),
        line((1536,p(west,-17,13.6)[1]),p(west,-17,13.6),p(west,-17,0),p(west,-48,0)),
        line(p(west,-17,0),(1536,p(west,-17,0)[1])),
        line((x,567),(X,567)),line((x-10,577),(x+10,557)),line((X-10,577),(X+10,557))])
    return f'''<svg class="um-trace" viewBox="0 0 1536 1024" fill="none" aria-hidden="true">
      <path d="{path}" stroke="#161819" stroke-width="6" opacity=".66"/>
      <path d="{path}" stroke="#ffefbc" stroke-width="2.6"/>
      <rect x="{(x+X)/2-93:.2f}" y="474" width="186" height="78" fill="#0f100fec"/>
      <text x="{(x+X)/2:.2f}" y="531" fill="#ffefbc" text-anchor="middle" font-family="Arial,sans-serif" font-size="52">{east-west} m</text></svg>'''

def project_page(base):
    src=(base/'urban.html').read_text(encoding='utf-8')
    path=base/'studies'/'urban-morphology'
    plans=json.loads((path/'geometry/metrics.json').read_text())
    audit=json.loads((path/'records/street_audit.json').read_text())
    for i,pl in enumerate(plans):
        w=pl['passage_at_quay_m']
        src=src.replace('[[plan'+str(w)+']]',plan(pl,i)).replace('[[trace'+str(w)+']]',overlay(pl))
        src=src.replace('[[angle'+str(w)+']]',f"{audit['plans'][i]['angle_degrees']:.1f}°")
    for key in ['protected_pixels','changed_outside_mask_before','changed_outside_mask_after']:
        src=src.replace('[['+key+']]', format(audit[key],','))
    assert '[[' not in src
    return src

