"""Generate the plan and rectilinear camera overlays from the West Quay dimensions."""
from pathlib import Path
import json

def line(points):
    return 'M'+'L'.join(f'{x:g} {-y:g}' for x,y in points)


def poly(rings):
    return ''.join(line(r)+'Z' for r in rings)


def blocks_path(wings, names):
    return ''.join(f'M{x} {-y}H{X}V{-Y}H{x}Z' for name in names
                   for x,y,X,Y,_ in wings[name])


def compass(site,x,y,size,ink):
    return f'''<g transform="translate({x} {y}) scale({size})" fill="{ink}">
      <path d="M0 -10 L3 6 0 4 -3 6Z" transform="rotate({site['angle']})"/>
      <text x="0" y="13" text-anchor="middle" font-family="Arial,sans-serif" font-size="7">N</text>
      </g>'''


def harbour_map(site):
    # Both states use the same local metres as Rhino. The original aerial is a
    # separate study because its context predates this map.
    out=['''<svg class="harbour" xmlns="http://www.w3.org/2000/svg" viewBox="-268 -264 536 402"
      role="img" aria-label="Former Lenexpo grounds opposite Opochininsky Garden. Hall 3 stands beside the proposal. North points to the upper left." font-family="Manrope,Arial,sans-serif">
      <defs><pattern id="harbour-wave" width="6" height="3" patternUnits="userSpaceOnUse"><path d="M0 1H6" stroke="#fcf9eb" opacity=".55" stroke-width=".34"/></pattern></defs>
      <rect x="-268" y="-264" width="536" height="402" fill="#ece9e1"/>''']
    for rings in site['green']:
        out.append(f'<path d="{poly(rings)}" fill="#cdd2bb" fill-rule="evenodd"/>')
    for w,path in sorted(site['roads'],reverse=True):
        color='#fffdf7' if w<3 else '#fffef9'
        out.append(f'<path d="{line(path)}" stroke="{color}" fill="none" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    out.append(f'''<path d="{poly(site['water'])}" fill="#9fbcc0"/>
    <path d="{poly(site['water'])}" fill="url(#harbour-wave)"/>
    <path d="{''.join(line(e) for e in site['quay'])}" fill="none" stroke="#64858b" stroke-width="1.1"/>''')
    for rings in site['piers']:
        out.append(f'<path d="{poly(rings)}" fill="#e1dace" stroke="#83837d" stroke-width=".5"/>')
    for remove in (False,True):
        d=''.join(poly(rings) for h,rings,r in site['buildings'] if r==remove)
        attr=' class="as-mapped"' if remove else ''
        out.append(f'''<g{attr}><path d="{d}" transform="translate(2.4 -3.2)" fill="#6a675c" opacity=".16"/>
        <path d="{d}" fill="{'#99958a' if remove else '#b3afa5'}" stroke="#78766d" stroke-width=".52" fill-rule="evenodd"/></g>''')
    out.append(f'''<path d="{line(site['plot'])}Z" fill="#fffdf4" fill-opacity=".26" stroke="#86654c" stroke-dasharray="3 2" stroke-width=".95"/>
    <g class="as-mapped" fill="#fff" font-size="11" text-anchor="middle">
      <text x="-23" y="2">2</text><text x="52" y="4">1</text>
    </g>
    <g class="site-proposal">
    <path d="M-51 0H82" stroke="#fffef9" stroke-width="7"/>
    <path d="{line(site['route'])}" stroke="#fffdf5" stroke-width="9"/>
    <path d="{line(site['route'])}" stroke="#b9522c" stroke-width="1.5" stroke-dasharray="4 2"/>
    <circle cx="0" cy="-86" r="2.65" fill="#b9522c"/>
    <path d="M-13 80h26v5h-26z" fill="#f3ede0" stroke="#765c48" stroke-width=".7"/>''')
    for width,m in site['wings'].items():
        attr=' hidden=""' if width!='15' else ''
        out.append(f'''<g data-width="{width}"{attr}>
          <path d="{blocks_path(m,'ABCD')}" transform="translate(4 -5)" fill="#453e31" opacity=".2"/>
          <path d="{blocks_path(m,'ACD')}" fill="#363937" stroke="#373936" stroke-width=".45"/>
          <path d="{blocks_path(m,'B')}" fill="#cc6a41" stroke="#944725" stroke-width=".45"/>
          <text x="{m["B"][0][2]-28}" y="45" fill="white" text-anchor="middle" font-size="10">B</text></g>''')
    out.append(f'''<g text-anchor="middle" font-size="10" fill="white">
        <text x="-43" y="-43.3">A</text><text x="43" y="-43.3">C</text>
        <text x="28" y="17.5">D</text></g></g>
    <g fill="#313b36" font-size="11.6" text-anchor="middle" style="paint-order:stroke" stroke="#ece9e1" stroke-width="2.5" stroke-linejoin="round">
      <text x="4" y="-171" stroke="#d3d8c6">Opochininsky Garden</text>
      <text x="0" y="-99" letter-spacing="1.25">Nalichnaya St</text>
      <text x="-99" y="-2" stroke="#b3afa5">Hall 3</text>
      <text x="206" y="103" font-size="11" stroke="#b3afa5" transform="rotate(-43 206 103)">Sea Terminal</text>
    </g>
    <g fill="#234149" font-size="9.4"><text x="-81" y="117" letter-spacing="1.3">HARBOUR</text></g>
    <g fill="#242922" font-size="8.5" transform="translate(-248 -240)">
      <rect x="-6" y="-12" width="124" height="22" fill="#faf8ef" fill-opacity=".94"/>
      <path d="M0 0h100M0 -3v6m50-6v6m50-6v6" stroke="#292b26" fill="none" stroke-width=".8"/>
      <text x="0" y="-4">0</text><text x="45" y="-4">50</text><text x="87" y="-4">100 m</text>
    </g><circle cx="237" cy="-232" r="21" fill="#faf8ef" opacity=".95"/>
    {compass(site,237,-235,1.3,'#222823')}
    </svg>''')
    return ''.join(out)


def plan(site, width):
    wings=site['wings'][str(width)]
    b=wings['B'][0][2]
    d=wings['D'][0][0]
    # Nearby retained structures in the local diagram frame.
    streets=''.join(line(points) for width_m,points in site['roads'] if width_m>=4 and
        any(abs(x)<125 and abs(y)<80 for x,y in points))
    context=''.join(poly(rings) for h,rings,removed in site['buildings'] if not removed
        and any(abs(x)<109 and abs(y)<100 for x,y in rings[0]))
    out=[f'''<svg class="um-map" xmlns="http://www.w3.org/2000/svg" viewBox="-108 -78 216 181" role="img" aria-label="Block B sits {site['clearance'][str(width)]} metres from Hall 3. S1 looks through a {d-b} metre opening towards the harbour.">
    <defs><pattern id="water{width}" width="3" height="3" patternTransform="rotate(32)" patternUnits="userSpaceOnUse"><path d="M0 0V3" stroke="#7195a1" stroke-width=".58"/></pattern></defs>
    <path d="{poly(site['water'])}" fill="url(#water{width})"/>
    <path d="{''.join(line(s) for s in site['quay'])}" fill="none" stroke="#aac4ca" stroke-width=".8"/>
    <path fill="#292b2a" d="{line(site['plot'])}Z" stroke="#87877c" stroke-width=".55" stroke-dasharray="2 2"/>
    <path d="{context}" fill="#474743" stroke="#95948a" stroke-width=".5"/>
    <text x="-101" y="-4" fill="#e1e1dc" font-family="Arial,sans-serif" font-size="7.5">Hall 3</text>
    <path stroke="#5b5c57" stroke-width="5.2" fill="none" d="{streets}M-52 0H82"/>
    <path d="M0 -78V80" stroke="#9c9b8e" stroke-width=".6" stroke-dasharray="2 1.8"/>
    <path d="M-13 80h26v5h-26Z" fill="#c6c3b9" stroke="#232521" stroke-width=".6"/>''']
    for name in 'ACDB':
        fill='#ed996c' if name=='B' else '#d3d2c9'
        out.append(f'<path d="{blocks_path(wings,name)}" fill="{fill}" stroke="#232323" stroke-width=".34"/>')
        x,y,X,Y,n=wings[name][0]
        out.append(f'<text x="{(x+X)/2}" y="{-(y+Y)/2+3.1}" text-anchor="middle" fill="#141414" font-size="8.6" font-family="Arial,sans-serif">{name}</text>')
    out.append(f'''<path d="M0 -5L{b*85/53:.2f} 80H{d*85/53:.2f}Z" fill="#9adcf0" fill-opacity=".29" stroke="#b3dcea" stroke-width=".75"/>
    <circle cx="0" cy="-5" r="2" stroke="#242424" stroke-width=".6" fill="#e1f3fc"/>
    <text x="0" y="-11" fill="#d2e8ee" font-family="Arial,sans-serif" font-size="7" text-anchor="middle">S1</text>
    <path d="M{b} 49v9M{d} 49v9 M{b} 54H{d}" stroke="#fafafa" stroke-width=".7" fill="none"/>
    <path d="M53 94h30m-30 -2v4m15 -4v4m15 -4v4" fill="none" stroke="#eee" stroke-width=".72"/>
    {compass(site,96,-45,.94,'#eee')}
    <text fill="#eee" font-family="Arial,sans-serif" font-size="6.8" x="85" y="96">30 m</text></svg>''')
    return ''.join(out)


def overlay(data):
    # S1 is 5 m inland from the origin, at z = 1.65. 36 mm sensor and 27 mm lens.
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

# Each view links a portfolio image to the matching model camera and graph.
VIEWS = [
    ('01_WQ_Harbour', 'quay-harbour', 'Harbour', 'From the water, the granite landing marks the opening between the brick and limestone blocks.'),
    ('02_WQ_Passage', 'quay-passage', 'Passage', 'Two people approach the water through the 15 m passage.'),
    ('04_WQ_Court', 'quay-court', 'Courtyard', 'Young trees in the sheltered courtyard of block B.'),
    ('06_WQ_Corner', 'quay-brick', 'Brickwork', 'Deep brick reveals along the east face of block B.'),
    ('07_WQ_Above', 'quay-above', 'From above', 'The route to the quay seen from above the inland blocks.')
]


def views(photo, expand, dimensions):
    gallery, rows, pairs = [], [], []
    for i, (file, key, label, alt) in enumerate(VIEWS):
        size = '94vw' if not i else '(max-width: 700px) 57vw, 28vw'
        image = photo(key, size, alt=alt, first=not i)
        gallery.append(f'''<figure>
          <a class="enlarge" data-title="{alt}" aria-label="Enlarge image. {alt}" href="/images/{key}.webp">{image}<span class="expand">{expand}</span></a>
          <figcaption>{'West Quay · View from the harbour' if not i else label}</figcaption>
        </figure>''')
        rows.append(f'''<div class="view-row">
          <button type="button" data-camera="{i}" aria-pressed="{'true' if not i else 'false'}" aria-controls="camera-{i}">{label}</button>
          <a download href="views/{file}.json" aria-label="Download {label} graph">JSON ↓</a>
          <a download href="views/{file}.zip" aria-label="Download {label} graph and inputs">ZIP ↓</a>
        </div>''')
        width, height = dimensions[key+'-1280']
        pairs.append(f'''<figure class="um-lens" data-pair="{i}" id="camera-{i}"{'' if not i else ' hidden'}>
          <div class="lens-stack">
            <img src="/images/{key}-1280.webp" width="{width}" height="{height}" loading="lazy" alt="{alt}">
            <img class="under" src="views/{file}-model.webp" loading="lazy" alt="Site model from the same camera.">
            <span class="divider" aria-hidden="true"><span>↔</span></span>
            <input type="range" min="0" max="100" value="45" aria-label="Reveal the {label.lower()} model">
          </div>
          <figcaption><span>{label}</span><span class="lens-control"><button type="button" aria-pressed="false" data-split="100">Model</button><button type="button" aria-pressed="false" data-split="0">View</button></span></figcaption>
        </figure>''')
    return {'cover': gallery[:1], 'gallery': gallery[1:], 'view_links': rows, 'view_pairs': pairs}


def project_page(base, photo, expand, dimensions):
    src=(base/'urban.html').read_text(encoding='utf-8')
    for key, fragments in views(photo, expand, dimensions).items():
        src=src.replace('[['+key+']]', '\n'.join(fragments))
    path=base/'studies'/'urban-morphology'
    plans=json.loads((path/'geometry/passages.json').read_text(encoding='utf-8'))
    records=json.loads((path/'records/daylight.json').read_text(encoding='utf-8'))
    site=json.loads((path/'geometry/harbour.json').read_text(encoding='utf-8'))
    src=src.replace('[[harbour]]',harbour_map(site))
    lon,lat=site['origin']
    src=src.replace('[[location]]',f'https://www.openstreetmap.org/?mlat={lat}&amp;mlon={lon}#map=17/{lat}/{lon}')
    frames, buttons, maps, angles, margins = [], [], [], [], []
    for i, (pl,run) in enumerate(zip(plans,records,strict=True)):
        w=pl['passage_at_quay_m']
        rec=run['measurements']
        assert rec['opening_m']==w and rec['changed_outside']==0
        assert rec['floor_area_proxy_m2']==pl['indicative_floor_area_m2']==40006
        active=w==15
        attr=f'data-width="{w}"' + ('' if active else ' hidden')
        file='/images/urban.webp' if w==18 else f'street-{w}.webp'
        frames.append(f'''<figure {attr}>
          <img src="{file}" width="1536" height="1024" loading="lazy" decoding="async" alt="Initial study of the {w} m passage between stone and brick facades, looking towards the harbour.">
          <img src="street-model-{w}.webp" class="um-model" width="1152" height="768" alt="Blender massing at {w} m, seen from S1." fetchpriority="low" loading="lazy">
          {overlay(pl)}
        </figure>''')
        buttons.append(f'<button type="button" data-setting="{w}" aria-label="{w} metres" aria-pressed="{str(active).lower()}">{w}<span> m</span></button>')
        maps.append(f'<div {attr}>{plan(site,w)}</div>')
        angles.append(f'<span {attr}>{rec["horizontal_angle_deg"]:.1f}°</span>')
        margins.append(f'<span {attr}>{site["clearance"][str(w)]:.1f} m</span>')
    assert len(frames)==7
    for tag,items in [('views',frames),('buttons',buttons),('plans',maps),('angles',angles),('margins',margins)]:
        src=src.replace('[['+tag+']]',''.join(items))
    src=src.replace('[[protected]]',format(records[3]['measurements']['protected'],','))
    # The original view tests and fitted model share the two measured corners.
    for p in plans:
        parts=site['wings'][str(p['passage_at_quay_m'])]
        assert all(parts[k][0]==p['wings'][k][0] for k in ('B','D'))
        assert sum((X-x)*(Y-y)*n for x,y,X,Y,n in sum(parts.values(),[]))==site['baseFloorArea']
    site['rise']=plans[0]['max_height_m']/max(v[-1] for v in sum(plans[0]['wings'].values(),[]))
    assert '[[' not in src.replace('[[geometry]]', '')
    return src.replace('[[geometry]]', json.dumps(site, separators=(',', ':')))
